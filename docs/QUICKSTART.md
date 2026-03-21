# Quick Start: Run Your First Evaluation

## Problem
The ZAI_API_KEY is invalid. We need a working API key to test the puzzles.

## Solution: Get an API Key

### Option 1: OpenAI (Recommended)

1. **Get API Key:**
   - Go to: https://platform.openai.com/api-keys
   - Create account / sign in
   - Generate new API key
   - Copy the key (starts with `sk-`)

2. **Set Environment Variable:**
   ```bash
   export OPENAI_API_KEY=sk-your-key-here
   ```

3. **Test Single Puzzle:**
   ```bash
   cd spatial-puzzle-eval
   python -m spatial_puzzle_eval.cli run \
     --model openai-gpt-4o-mini \
     --puzzle-id reading_000 \
     --representations ascii_symbol \
     --verbose
   ```

   **Cost:** ~$0.002 (less than a penny)

### Option 2: DeepSeek (Cheapest)

1. **Get API Key:**
   - Go to: https://platform.deepseek.com/
   - Create account
   - Get API key

2. **Set Environment Variable:**
   ```bash
   export DEEPSEEK_API_KEY=your-key-here
   ```

3. **Test Single Puzzle:**
   ```bash
   cd spatial-puzzle-eval
   python -m spatial_puzzle_eval.cli run \
     --model deepseek-chat \
     --puzzle-id reading_000 \
     --representations ascii_symbol \
     --verbose
   ```

   **Cost:** ~$0.001 (even cheaper)

### Option 3: Fix ZAI Key

1. **Get New Key:**
   - Go to: https://discord.gg/zukijourney
   - Follow instructions to get API key

2. **Update Environment:**
   ```bash
   export ZAI_API_KEY=your-new-key-here
   ```

3. **Test:**
   ```bash
   cd spatial-puzzle-eval
   python -m spatial_puzzle_eval.cli run \
     --model zai-glm-4.7 \
     --puzzle-id reading_000 \
     --representations ascii_symbol \
     --verbose
   ```

---

## Quick Test Commands

### Test Single Puzzle (< 1 minute)
```bash
cd spatial-puzzle-eval

# Test with ASCII representation
python -m spatial_puzzle_eval.cli run \
  --model openai-gpt-4o-mini \
  --puzzle-id reading_000 \
  --representations ascii_symbol \
  --verbose
```

### Test Multiple Representations (2-3 minutes)
```bash
# Compare ASCII vs List format
python -m spatial_puzzle_eval.cli run \
  --model openai-gpt-4o-mini \
  --puzzle-id reading_000 \
  --representations ascii_symbol list \
  --verbose
```

### Run Pilot (5-10 minutes)
```bash
# Test 5 puzzles across different categories
python -m spatial_puzzle_eval.cli run \
  --model openai-gpt-4o-mini \
  --count 1 \
  --category reading adjacency io power underground \
  --representations ascii_symbol \
  --verbose
```

### View Results
```bash
# View detailed results
cat .spatial_eval/results.json

# View analysis
cat .spatial_eval/analysis.json

# View per-puzzle log
cat .spatial_eval/eval_log.jsonl
```

---

## What to Expect

### Success Looks Like:
```
[RUN] Starting puzzle: reading_000 with ascii_symbol
[RUN] Task: How many transport-belt are on the map?
[RUN] Expected answer: 7
[RUN] Iteration 1/10 - calling LLM...
[LLM] Response received (245 tokens)
[RUN] ✓ SOLVED in 1 iteration, 245 tokens
[  1/1] ✓ PASS  reading_000   ascii_symbol
```

### Failure Modes:
```
[LLM] ERROR: Invalid API key
[RUN] ✗ FAILED - exception

# OR

[LLM] Response received
[RUN] Agent answer: "6" (expected: 7)
[RUN] ✗ FAILED - wrong answer
```

---

## Cost Estimates

| Test | Model | Puzzles | Cost |
|------|-------|---------|------|
| Single puzzle | gpt-4o-mini | 1 | $0.002 |
| Compare reps | gpt-4o-mini | 2 | $0.004 |
| Pilot (5 puzzles) | gpt-4o-mini | 5 | $0.02 |
| Full eval (52 puzzles) | gpt-4o-mini | 52 | $0.25 |
| Full eval | gpt-4o | 52 | $2.50 |

---

## Troubleshooting

### "API key not found"
- Verify the key is set: `echo $OPENAI_API_KEY`
- Check the key is correct (no extra spaces)
- Make sure you're using the right model prefix (openai-, zai-, deepseek-)

### "Rate limit exceeded"
- Wait a few seconds between calls
- Use `--parallel 1` to run sequentially
- Consider upgrading API tier

### "Model not found"
- Use correct model names:
  - OpenAI: `openai-gpt-4o`, `openai-gpt-4o-mini`, `openai-gpt-3.5-turbo`
  - DeepSeek: `deepseek-chat`
  - ZAI: `zai-glm-4.7`

---

## Next Steps After First Successful Run

1. **Compare Representations:**
   ```bash
   python -m spatial_puzzle_eval.cli run \
     --model openai-gpt-4o-mini \
     --puzzle-id reading_000 adjacency_000 io_000 \
     --representations list ascii_symbol bounding_box hybrid \
     --verbose
   ```

2. **Run Full Category:**
   ```bash
   python -m spatial_puzzle_eval.cli run \
     --model openai-gpt-4o-mini \
     --category reading \
     --count 4 \
     --representations ascii_symbol \
     --verbose
   ```

3. **Analyze Results:**
   ```bash
   python -m spatial_puzzle_eval.cli analyze \
     --results-file .spatial_eval/results.json
   ```

---

## What We're Testing

**Research Question:** Which spatial representation helps LLMs reason best?

**Representations:**
- `list` - Entity list (baseline)
- `ascii_symbol` - ASCII art grid
- `bounding_box` - Coordinate ranges
- `hybrid` - List + mini-map
- `row_based` - Row-by-row format
- `coord_only` - Minified coordinates

**Metrics:**
- Success rate
- Token efficiency
- Iteration count
- Failure modes

---

## Questions?

- Check `docs/PILOT_TEST_RESULTS.md` for detailed test results
- Check `docs/EVALUATION_OF_SPATIAL_PUZZLE_EVAL.md` for system assessment
- Check `ROADMAP.md` for project plan

**You're ready to go!** Just get an API key and run the test.
