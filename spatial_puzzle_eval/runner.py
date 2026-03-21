"""Spatial eval runner - executes puzzles with LLM agent."""

import asyncio
import sys
import time
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from pathlib import Path
import json


def _log(msg: str):
    """Print with immediate flush so output appears in non-TTY contexts."""
    print(msg, flush=True)

from .formatters import (
    GameState, Entity, Direction, ALL_FORMATTERS
)
from .puzzles import Puzzle, PuzzleResult, PuzzleGenerator


@dataclass
class AgentAction:
    """An action taken by the agent."""
    action_type: str  # "place", "move", "answer", etc.
    params: dict
    result: str  # Success/failure message
    success: bool


@dataclass
class MockEnvironment:
    """Mock Factorio environment for puzzles (no real game needed)."""
    state: GameState
    
    def execute_action(self, action: AgentAction) -> tuple[bool, str]:
        """Execute an action and return (success, message)."""
        if action.action_type == "place":
            return self._place_entity(action.params)
        elif action.action_type == "answer":
            return True, f"Answer recorded: {action.params.get('answer')}"
        else:
            return False, f"Unknown action type: {action.action_type}"
    
    # Resource types that mining drills can be placed on top of
    PLACEABLE_ON_RESOURCES = {"iron-ore", "copper-ore", "coal", "stone", "uranium-ore"}
    MINING_ENTITIES = {"burner-mining-drill", "electric-mining-drill", "pumpjack"}

    def _place_entity(self, params: dict) -> tuple[bool, str]:
        """Place an entity at a position.
        
        Coordinate system: All coordinates are integers representing the TOP-LEFT
        tile of an entity. For 2x2 entities like drills and furnaces, placing at
        (5, 5) means the entity occupies tiles (5,5), (6,5), (5,6), (6,6).
        
        Do NOT use half-coordinates like (5.5, 5.5) - use integer top-left only.
        """
        name = params.get("name")
        x = params.get("x")
        y = params.get("y")
        width = params.get("width", 1)
        height = params.get("height", 1)
        direction = params.get("direction")
        
        if name is None or x is None or y is None:
            return False, "Missing required parameters: name, x, y"
        
        # Check if position is valid
        if x < 0 or y < 0 or x + width > self.state.width or y + height > self.state.height:
            return False, f"Position ({x}, {y}) is out of bounds (map is {self.state.width}x{self.state.height})"
        
        # Check if position is occupied
        # Special case: mining drills can be placed ON resources (that's the point!)
        is_mining_entity = name in self.MINING_ENTITIES
        
        for ex in range(x, x + width):
            for ey in range(y, y + height):
                for existing in self.state.entities:
                    if existing.occupies(ex, ey):
                        # Resources (ore/coal/stone) are ground tiles — any entity can be placed on them
                        if existing.name in self.PLACEABLE_ON_RESOURCES:
                            continue
                        return False, f"Position ({ex}, {ey}) is occupied by {existing.name}"
        
        # Place entity
        # Normalize direction aliases (DOWN→SOUTH, UP→NORTH, etc.)
        DIRECTION_ALIASES = {"DOWN": "SOUTH", "UP": "NORTH", "LEFT": "WEST", "RIGHT": "EAST"}
        if direction:
            direction = DIRECTION_ALIASES.get(direction, direction)
        dir_enum = Direction[direction] if direction else None
        entity = Entity(
            name=name,
            x=x, y=y,
            width=width, height=height,
            direction=dir_enum,
        )
        self.state.entities.append(entity)
        
        return True, f"Placed {name} at ({x}, {y})"
    
    def get_state(self) -> GameState:
        """Get current state."""
        return self.state


class SpatialEvalRunner:
    """Runner for spatial representation evaluation."""
    
    def __init__(
        self,
        llm_call: Optional[Callable] = None,
        formatters: Dict[str, Callable] = None,
        output_dir: str = ".fle/spatial_eval",
    ):
        self.llm_call = llm_call
        self.formatters = formatters or ALL_FORMATTERS
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def format_puzzle(self, puzzle: Puzzle, representation: str) -> str:
        """Format puzzle for the LLM."""
        formatter = self.formatters.get(representation)
        if not formatter:
            raise ValueError(f"Unknown representation: {representation}")
        
        state_str = formatter(puzzle.initial_state)
        
        return f"""## Task
{puzzle.task}

## Current State
{state_str}

## Instructions
Analyze the state and provide your answer or actions. 

For placement tasks, respond with: PLACE <entity> AT (<x>, <y>) [FACING <direction>]

COORDINATE SYSTEM:
- All coordinates are INTEGERS representing the TOP-LEFT tile of an entity
- For 2x2 entities (drills, furnaces), placing at (5, 5) means it occupies tiles (5,5), (6,5), (5,6), (6,6)
- Do NOT use half-coordinates like (5.5, 5.5) - always use integer top-left position
- Mining drills can be placed directly ON ore patches (that's where they mine from!)

For reading/answer tasks, respond with your answer directly.

Your response:"""
    
    def parse_agent_response(self, response: str) -> List[AgentAction]:
        """Parse LLM response into actions.
        
        Supports formats:
        - PLACE <entity> AT (<x>, <y>) [FACING <direction>]
        - PLACE <entity> AT <x> <y>
        - answer: <answer>
        - Just a number or coordinate for reading puzzles
        """
        import re
        actions = []
        
        # Normalize response
        response = response.strip()
        
        # Pattern 1: PLACE <entity> AT (x, y) [FACING/KWARG direction]
        place_pattern_1 = re.compile(
            r'PLACE\s+(\S+)\s+AT\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)'
            r'(?:\s+(?:FACING|facing|FACING\s*:?)\s*(\w+))?',
            re.IGNORECASE
        )
        
        for match in place_pattern_1.finditer(response):
            entity_name = match.group(1).lower().replace('-', '_')
            entity_name = self._normalize_entity_name(entity_name)
            x, y = int(match.group(2)), int(match.group(3))
            direction = match.group(4).upper() if match.group(4) else None
            
            actions.append(AgentAction(
                action_type="place",
                params={"name": entity_name, "x": x, "y": y, "direction": direction},
                result="",
                success=False,
            ))
        
        # Pattern 2: PLACE <entity> AT <x> <y> (no parens)
        if not actions:
            place_pattern_2 = re.compile(
                r'PLACE\s+(\S+)\s+AT\s+(\d+)\s+(\d+)'
                r'(?:\s+(?:FACING|facing)\s*(\w+))?',
                re.IGNORECASE
            )
            for match in place_pattern_2.finditer(response):
                entity_name = self._normalize_entity_name(match.group(1).lower())
                x, y = int(match.group(2)), int(match.group(3))
                direction = match.group(4).upper() if match.group(4) else None
                
                actions.append(AgentAction(
                    action_type="place",
                    params={"name": entity_name, "x": x, "y": y, "direction": direction},
                    result="",
                    success=False,
                ))
        
        # Pattern 3: For reading puzzles, extract direct answers
        answer_match = re.search(r'(?:answer|Answer|ANSWER)[:\s]+(.+?)(?:\n|$)', response)
        if answer_match:
            actions.append(AgentAction(
                action_type="answer",
                params={"answer": answer_match.group(1).strip()},
                result="",
                success=False,
            ))
        
        # Check for coordinate answer (x, y)
        coord_match = re.search(r'\((\d+)\s*,\s*(\d+)\)', response)
        if coord_match and not actions:
            if 'PLACE' not in response.upper():
                actions.append(AgentAction(
                    action_type="answer",
                    params={"answer": f"({coord_match.group(1)}, {coord_match.group(2)})"},
                    result="",
                    success=False,
                ))
        
        # Check for direction answer
        direction_answer = re.search(r'\b(NORTH|SOUTH|EAST|WEST)\b', response, re.IGNORECASE)
        if direction_answer and not actions:
            word = direction_answer.group(1).upper()
            context_start = max(0, direction_answer.start() - 50)
            context = response[context_start:direction_answer.start()]
            if 'PLACE' not in context.upper() and 'FACING' not in context.upper():
                actions.append(AgentAction(
                    action_type="answer",
                    params={"answer": word},
                    result="",
                    success=False,
                ))
        
        # Check for just a number (counting puzzles)
        if not actions:
            numbers = re.findall(r'\b(\d+)\b', response)
            if numbers and len(numbers) == 1:
                actions.append(AgentAction(
                    action_type="answer",
                    params={"answer": numbers[0]},
                    result="",
                    success=False,
                ))
        
        return actions
    
    def _normalize_entity_name(self, name: str) -> str:
        """Normalize entity name to match Factorio conventions."""
        aliases = {
            'drill': 'burner-mining-drill',
            'mining-drill': 'burner-mining-drill',
            'mining_drill': 'burner-mining-drill',
            'furnace': 'stone-furnace',
            'stone-furnace': 'stone-furnace',
            'electric-furnace': 'electric-furnace',
            'belt': 'transport-belt',
            'transport-belt': 'transport-belt',
            'transport_belt': 'transport-belt',
            'inserter': 'inserter',
            'fast-inserter': 'fast-inserter',
            'stack-inserter': 'stack-inserter',
            'chest': 'iron-chest',
            'iron-chest': 'iron-chest',
            'iron_chest': 'iron-chest',
            'assembler': 'assembling-machine-1',
            'assembling-machine': 'assembling-machine-1',
            'assembling_machine': 'assembling-machine-1',
            'assembling-machine-1': 'assembling-machine-1',
            'assembling_machine_1': 'assembling-machine-1',
            'assembling-machine-1': 'assembling-machine-1',
            'assembling_machine_1': 'assembling-machine-1',
            'pole': 'small-electric-pole',
            'electric-pole': 'small-electric-pole',
            'small-electric-pole': 'small-electric-pole',
            'splitter': 'splitter',
            'underground-belt': 'underground-belt',
            'pipe': 'pipe',
        }
        name = name.replace('_', '-')
        return aliases.get(name, name)
    
    def extract_response_content(self, response) -> tuple[str, str, int]:
        """Extract text content, reasoning content, and token count from LLM response.

        Returns:
            (content, reasoning, tokens)
        """
        tokens = 0
        reasoning = ""

        # Handle different response types
        if isinstance(response, str):
            return response, "", len(response.split())

        # OpenAI-style ChatCompletion
        if hasattr(response, 'choices') and response.choices:
            msg = response.choices[0].message
            content = msg.content or ""
            if hasattr(msg, 'reasoning_content') and msg.reasoning_content:
                reasoning = msg.reasoning_content
            # Reasoning models put CoT in reasoning_content;
            # actual answer is in content. If content is empty, fall back.
            if not content and reasoning:
                content = reasoning
            if hasattr(response, 'usage') and response.usage:
                tokens = response.usage.total_tokens
            else:
                tokens = len(content.split()) * 1.3
            return content, reasoning, int(tokens)

        # Dict with content
        if isinstance(response, dict):
            content = response.get('content', str(response))
            reasoning = response.get('reasoning_content', '')
            if 'usage' in response:
                tokens = response['usage'].get('total_tokens', 0)
            else:
                tokens = len(content.split()) * 1.3
            return content, reasoning, int(tokens)

        # Fallback
        return str(response), "", len(str(response).split())
    
    def check_answer(self, response_text: str, expected_answer: str) -> bool:
        """Check if response contains the expected answer."""
        if not expected_answer:
            return False
        
        # Normalize both
        response_clean = response_text.strip().lower()
        expected_clean = expected_answer.strip().lower()
        
        # Exact match
        if expected_clean in response_clean:
            return True
        
        # Try to extract number for numeric answers
        import re
        numbers = re.findall(r'\d+', response_clean)
        expected_numbers = re.findall(r'\d+', expected_clean)
        if numbers and expected_numbers:
            return numbers[0] == expected_numbers[0]
        
        return False
    
    async def run_puzzle(
        self,
        puzzle: Puzzle,
        representation: str,
        max_iterations: int = None,
        verbose: bool = False,
    ) -> PuzzleResult:
        """Run a single puzzle with the LLM agent."""
        max_iterations = max_iterations or puzzle.max_iterations
        start_time = time.time()
        
        if verbose:
            print(f"\n[RUN] Starting puzzle: {puzzle.id} with {representation}")
            print(f"[RUN] Task: {puzzle.task[:60]}...")
            print(f"[RUN] Expected answer: {puzzle.expected_answer}")
        
        # Create environment
        env = MockEnvironment(state=GameState(
            width=puzzle.initial_state.width,
            height=puzzle.initial_state.height,
            entities=list(puzzle.initial_state.entities),  # Copy
        ))
        
        # Format prompt
        prompt = self.format_puzzle(puzzle, representation)
        
        if verbose:
            print(f"[RUN] Prompt length: {len(prompt)} chars")
        
        iterations = 0
        tokens_used = 0
        agent_responses = []
        agent_reasoning = []
        actions_taken = []
        success = False
        error_type = None
        error_message = None
        
        for i in range(max_iterations):
            iterations += 1
            
            if verbose:
                print(f"[RUN] Iteration {i+1}/{max_iterations} - calling LLM...")
            
            if self.llm_call is None:
                error_type = "no_llm"
                error_message = "No LLM provided"
                if verbose:
                    print(f"[RUN] ERROR: {error_message}")
                break
            
            try:
                # Call LLM
                call_start = time.time()
                response = await self.llm_call(prompt)
                call_time = time.time() - call_start
                
                if verbose:
                    print(f"[RUN] LLM responded in {call_time:.1f}s")
                
                # Extract content properly
                response_text, reasoning_text, response_tokens = self.extract_response_content(response)
                tokens_used += response_tokens
                agent_responses.append(response_text)
                if reasoning_text:
                    agent_reasoning.append(reasoning_text)

                if verbose:
                    if reasoning_text:
                        _log(f"[RUN] Reasoning ({len(reasoning_text)} chars): {reasoning_text[:200]}...")
                    _log(f"[RUN] Response ({response_tokens} tokens):\n{response_text}\n---")
                
                # For reading puzzles with expected_answer, check directly
                if puzzle.expected_answer:
                    if self.check_answer(response_text, puzzle.expected_answer):
                        success = True
                        if verbose:
                            print(f"[RUN] Answer matched! Success!")
                        break
                
                # Parse response for actions
                actions = self.parse_agent_response(response_text)
                
                if verbose:
                    print(f"[RUN] Parsed {len(actions)} actions")
                
                if not actions:
                    if verbose:
                        print(f"[RUN] No actions parsed, continuing...")
                    continue
                
                # Execute actions
                for action in actions:
                    action_success, action_result = env.execute_action(action)
                    action.success = action_success
                    action.result = action_result
                    actions_taken.append({
                        "type": action.action_type,
                        "params": action.params,
                        "success": action_success,
                        "result": action_result,
                    })
                    if verbose:
                        status = "OK" if action_success else "FAIL"
                        print(f"[RUN] Action {action.action_type}: {status} - {action_result}")
                
                # Check if solved via validator
                if puzzle.validator(env.get_state()):
                    success = True
                    if verbose:
                        print(f"[RUN] Validator passed! Success!")
                    break
                
                # Update prompt with new state
                state_str = self.formatters[representation](env.get_state())
                prompt = f"""## Task
{puzzle.task}

## Current State
{state_str}

## Previous Actions
{chr(10).join(f"- {a['type']}: {a['result']}" for a in actions_taken[-5:])}

## Instructions
For placement tasks, respond with: PLACE <entity> AT (<x>, <y>) [FACING <direction>]
- Coordinates are INTEGER top-left positions (no .5 values)
- Mining drills go ON ore patches
For reading/answer tasks, respond with your answer directly.

Continue. Your response:"""
                
            except Exception as e:
                error_type = "exception"
                error_message = str(e)
                if verbose:
                    print(f"[RUN] EXCEPTION: {e}")
                break
        
        elapsed = time.time() - start_time
        
        if verbose:
            print(f"[RUN] Done in {elapsed:.1f}s. Success={success}, Iterations={iterations}")
        
        return PuzzleResult(
            puzzle_id=puzzle.id,
            representation=representation,
            success=success,
            iterations=iterations,
            tokens_used=int(tokens_used),
            time_seconds=elapsed,
            error_type=error_type,
            error_message=error_message,
            agent_responses=agent_responses,
            agent_reasoning=agent_reasoning,
            actions_taken=actions_taken,
            final_state=env.get_state(),
        )
    
    def _save_individual_result(self, result: PuzzleResult):
        """Save a single puzzle result to its own JSON file immediately."""
        results_dir = self.output_dir / "results"
        results_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{result.puzzle_id}_{result.representation}.json"
        path = results_dir / filename
        with open(path, "w") as f:
            json.dump(result.to_dict(), f, indent=2)

    async def run_eval(
        self,
        puzzles: List[Puzzle],
        representations: List[str] = None,
        verbose: bool = False,
        parallel: int = 0,
    ) -> Dict[str, List[PuzzleResult]]:
        """Run all puzzles with all representations.

        Args:
            parallel: Max concurrent LLM calls. 0 = sequential (default).
        """
        representations = representations or list(self.formatters.keys())

        total = len(puzzles) * len(representations)
        eval_start = time.time()

        # Build flat list of (rep, puzzle) pairs
        tasks = [(rep, puzzle) for rep in representations for puzzle in puzzles]

        if parallel > 0:
            # Parallel execution with semaphore
            sem = asyncio.Semaphore(parallel)
            done_count = 0
            total_tokens = 0
            successes = 0

            async def run_one(rep, puzzle):
                nonlocal done_count, total_tokens, successes
                async with sem:
                    result = await self.run_puzzle(puzzle, rep, verbose=verbose)
                    self._save_individual_result(result)
                    done_count += 1
                    total_tokens += result.tokens_used
                    if result.success:
                        successes += 1
                    elapsed = time.time() - eval_start
                    status = "OK" if result.success else "FAIL"
                    err = f" ({result.error_type})" if result.error_type else ""
                    _log(
                        f"[{done_count:3d}/{total}] {status}{err:10s} "
                        f"{result.time_seconds:6.1f}s  {result.tokens_used:6d}tok  "
                        f"{puzzle.id:30s} {rep:15s}  "
                        f"(running {elapsed:.0f}s, {successes}/{done_count} pass)"
                    )
                    return rep, result

            flat_results = await asyncio.gather(
                *(run_one(rep, puzzle) for rep, puzzle in tasks)
            )

            # Regroup by representation
            results = {rep: [] for rep in representations}
            for rep, result in flat_results:
                results[rep].append(result)
        else:
            # Sequential execution (original behavior)
            results = {}
            done_count = 0
            total_tokens = 0
            successes = 0

            for rep in representations:
                results[rep] = []
                for puzzle in puzzles:
                    result = await self.run_puzzle(puzzle, rep, verbose=verbose)
                    self._save_individual_result(result)
                    results[rep].append(result)
                    done_count += 1
                    total_tokens += result.tokens_used
                    if result.success:
                        successes += 1
                    elapsed = time.time() - eval_start
                    status = "OK" if result.success else "FAIL"
                    err = f" ({result.error_type})" if result.error_type else ""
                    _log(
                        f"[{done_count:3d}/{total}] {status}{err:10s} "
                        f"{result.time_seconds:6.1f}s  {result.tokens_used:6d}tok  "
                        f"{puzzle.id:30s} {rep:15s}  "
                        f"(running {elapsed:.0f}s, {successes}/{done_count} pass)"
                    )

        total_elapsed = time.time() - eval_start
        total_tokens = sum(r.tokens_used for rep_results in results.values() for r in rep_results)
        total_success = sum(1 for rep_results in results.values() for r in rep_results if r.success)
        print(f"\n{'='*70}")
        print(f"Eval complete: {total_success}/{total} passed in {total_elapsed:.1f}s  ({total_tokens} tokens)")
        print(f"{'='*70}")

        # Save detailed per-puzzle log
        log_path = self.output_dir / "eval_log.jsonl"
        with open(log_path, "w") as f:
            for rep, rep_results in results.items():
                for i, result in enumerate(rep_results):
                    entry = {
                        "puzzle_id": result.puzzle_id,
                        "representation": rep,
                        "success": result.success,
                        "iterations": result.iterations,
                        "tokens_used": result.tokens_used,
                        "time_seconds": round(result.time_seconds, 2),
                        "error_type": result.error_type,
                        "error_message": result.error_message,
                    }
                    f.write(json.dumps(entry) + "\n")
        print(f"Detailed log: {log_path}")

        return results
    
    def save_results(
        self,
        results: Dict[str, List[PuzzleResult]],
        filename: str = "results.json",
    ):
        """Save results to JSON file."""
        output = {}
        for rep, rep_results in results.items():
            output[rep] = [r.to_dict() for r in rep_results]
        
        path = self.output_dir / filename
        with open(path, "w") as f:
            json.dump(output, f, indent=2)
        
        print(f"Results saved to {path}")
    
    def analyze_results(
        self,
        results: Dict[str, List[PuzzleResult]],
    ) -> Dict[str, Dict[str, Any]]:
        """Analyze results and compute metrics."""
        analysis = {}
        
        for rep, rep_results in results.items():
            total = len(rep_results)
            successes = sum(1 for r in rep_results if r.success)
            
            analysis[rep] = {
                "total": total,
                "successes": successes,
                "success_rate": successes / total if total > 0 else 0,
                "avg_iterations": sum(r.iterations for r in rep_results) / total if total > 0 else 0,
                "avg_tokens": sum(r.tokens_used for r in rep_results) / total if total > 0 else 0,
                "avg_time": sum(r.time_seconds for r in rep_results) / total if total > 0 else 0,
                "errors": {
                    "spatial": sum(1 for r in rep_results if r.error_type == "spatial"),
                    "syntax": sum(1 for r in rep_results if r.error_type == "syntax"),
                    "timeout": sum(1 for r in rep_results if r.error_type == "timeout"),
                },
            }
        
        return analysis
    
    def print_summary(self, analysis: Dict[str, Dict[str, Any]]):
        """Print analysis summary."""
        print("\n" + "=" * 70)
        print("SPATIAL REPRESENTATION EVALUATION RESULTS")
        print("=" * 70)
        
        # Sort by success rate
        sorted_reps = sorted(
            analysis.items(),
            key=lambda x: x[1]["success_rate"],
            reverse=True,
        )
        
        print(f"\n{'Representation':<20} {'Success Rate':>12} {'Avg Iter':>10} {'Avg Tokens':>12}")
        print("-" * 56)
        
        for rep, stats in sorted_reps:
            print(f"{rep:<20} {stats['success_rate']*100:>11.1f}% {stats['avg_iterations']:>10.1f} {stats['avg_tokens']:>12.0f}")
        
        print("\n" + "=" * 70)


async def demo():
    """Demo the eval runner without LLM."""
    from .puzzles import PuzzleGenerator
    
    print("Generating puzzles...")
    generator = PuzzleGenerator(seed=42)
    puzzles = generator.generate_balanced_set(count_per_category=2)
    
    print(f"Generated {len(puzzles)} puzzles")
    
    # Create runner without LLM
    runner = SpatialEvalRunner()
    
    # Show puzzle formatted with different representations
    puzzle = puzzles[0]
    print(f"\n\nPuzzle: {puzzle.id}")
    print(f"Task: {puzzle.task}")
    
    for rep in ["list", "bounding_box", "row_based", "hybrid"]:
        print(f"\n{'='*60}")
        print(f"Representation: {rep}")
        print("=" * 60)
        print(runner.format_puzzle(puzzle, rep))


if __name__ == "__main__":
    asyncio.run(demo())
