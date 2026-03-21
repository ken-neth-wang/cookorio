# Fix ZAI API Key

## Current Issue

Your ZAI API key is being rejected with a 401 error:

```
Error: The provided API key "6ed47b107b5d405f9d37d2d953cd3c5f.xaMGCYnD7V3uu2pn"
was not found in our system.
```

## Quick Fix

### Step 1: Get a Valid ZAI API Key

1. Go to: https://discord.gg/zukijourney
2. Follow the instructions to get a new API key
3. Copy the new key

### Step 2: Update Your Environment

```bash
# Replace with your new key
export ZAI_API_KEY=your-new-valid-key-here

# Verify it's set
echo "Key: ${ZAI_API_KEY:0:20}..."
```

### Step 3: Test the Key

```bash
cd spatial-puzzle-eval
python3 -c "
import os
import asyncio
from openai import AsyncOpenAI

async def test():
    client = AsyncOpenAI(
        api_key=os.environ.get('ZAI_API_KEY'),
        base_url='https://api.zukijourney.com/v1'
    )
    response = await client.chat.completions.create(
        model='glm-4.7',
        messages=[{'role': 'user', 'content': 'Say hello'}],
        max_tokens=50
    )
    print(f'✅ Success! Response: {response.choices[0].message.content}')

asyncio.run(test())
"
```

### Step 4: Run the Evaluation

```bash
cd spatial-puzzle-eval
python -m spatial_puzzle_eval.cli run \
  --model zai-glm-4.7 \
  --puzzle-id reading_000 \
  --representations ascii_symbol \
  --verbose
```

---

## Alternative: Use OpenAI or DeepSeek

If you want to test right now without waiting:

### Option 1: OpenAI
```bash
export OPENAI_API_KEY=sk-your-openai-key-here

python -m spatial_puzzle_eval.cli run \
  --model openai-gpt-4o-mini \
  --puzzle-id reading_000 \
  --representations ascii_symbol \
  --verbose
```

### Option 2: DeepSeek
```bash
export DEEPSEEK_API_KEY=your-deepseek-key-here

python -m spatial_puzzle_eval.cli run \
  --model deepseek-chat \
  --puzzle-id reading_000 \
  --representations ascii_symbol \
  --verbose
```

---

## Common Issues

### Key Format
- ZAI keys typically look like: `xxxxxx.xxxxxx`
- Make sure there are no extra spaces or newlines
- The key should be in quotes if it has special characters

### Environment Not Loading
If you have a `.env` file:
```bash
# Option 1: Source it manually
export $(cat .env | xargs)

# Option 2: Use python-dotenv
pip install python-dotenv
```

### Wrong Base URL
The code automatically uses: `https://api.zukijourney.com/v1`
If you need a different URL, you can modify `llm.py`.

---

## Once the Key Works

Run a full test across multiple puzzle categories:

```bash
cd spatial-puzzle-eval

# Test 5 puzzles from different categories
python -m spatial_puzzle_eval.cli run \
  --model zai-glm-4.7 \
  --count 1 \
  --category reading adjacency io power underground \
  --representations ascii_symbol \
  --verbose
```

This will test the full evaluation pipeline! 🚀
