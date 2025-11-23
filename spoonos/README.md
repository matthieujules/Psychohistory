# PsychoHistory SpoonOS Integration

This directory contains the SpoonOS integration for PsychoHistory, enabling AI agents to generate probability forecasts for future events.

## Overview

**SpoonOS** is an Agentic Operating System framework for building AI agents with Web3 integration. This integration exposes PsychoHistory's forecasting capabilities as a SpoonOS tool, allowing agents to:

- Generate probability trees for future events
- Conduct historical research-backed analysis
- Create branching outcome scenarios with probabilities
- Integrate forecasting into agentic workflows

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    SpoonOS Agent                        │
│  (ReAct agent with reasoning + action capabilities)     │
└────────────────┬────────────────────────────────────────┘
                 │
                 │ Uses tool
                 ▼
┌─────────────────────────────────────────────────────────┐
│             PsychoHistoryTool (MCP Tool)                │
│  • generate_forecast(event, context, timeframe)         │
│  • Wraps PsychoHistory API                              │
└────────────────┬────────────────────────────────────────┘
                 │
                 │ HTTP/SSE
                 ▼
┌─────────────────────────────────────────────────────────┐
│           PsychoHistory Next.js App                     │
│  • Tree generation API (/api/generate-tree/stream)      │
│  • Agentic research (DeepSeek V3.1)                     │
│  • Probability synthesis (DeepSeek R1)                  │
└─────────────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.12+
- PsychoHistory Next.js app running (`npm run dev`)
- API keys for LLM providers (Anthropic, OpenAI, or DeepSeek)

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv spoon-env
source spoon-env/bin/activate  # On Windows: spoon-env\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys
```

### 2. Start PsychoHistory API

In a separate terminal:
```bash
cd ..  # Back to project root
npm run dev
```

The app should be running at `http://localhost:3000`

### 3. Run Agent

```bash
# Interactive demo
python run_agent.py

# Run tests
python run_agent.py --test

# Generate specific forecast
python run_agent.py --forecast "OpenAI releases GPT-5"
```

## Files

### Core Files

- **`psychohistory_tool.py`** - SpoonOS MCP tool implementation
  - `PsychoHistoryTool` class wraps the forecasting API
  - `generate_forecast()` method for creating probability trees
  - `get_tool_definition()` returns OpenAI function schema
  - Handles streaming SSE events from API

- **`config.json`** - SpoonOS agent configuration
  - Agent definitions (psychohistory_forecaster, psychohistory_simple)
  - Model settings and fallback chains
  - Tool registrations

- **`run_agent.py`** - Standalone agent runner
  - Interactive demo mode
  - Automated test suite
  - Single forecast generation
  - Simple agentic query processing

### Configuration Files

- **`.env.example`** - Environment template
- **`.gitignore`** - Ignore patterns
- **`requirements.txt`** - Python dependencies
- **`README.md`** - This file

## Usage Examples

### Example 1: Interactive Mode

```bash
python run_agent.py

You: What if Trump wins the 2024 election?

🤖 Agent received query: What if Trump wins the 2024 election?
🔮 Generating forecast for extracted event: Trump wins the 2024 election

✅ Forecast Generated Successfully!

Generated 15-node forecast tree for: Trump wins the 2024 election

📊 Statistics:
   • Total outcome nodes: 15
   • Generation time: 45.23s
   • Tree depth: 3 levels
```

### Example 2: Test Suite

```bash
python run_agent.py --test

🧪 PsychoHistory SpoonOS Integration - Test Suite
======================================================================

[Test 1/3] API Connection Test
   ✅ PASSED: API is reachable

[Test 2/3] Tool Definition Test
   ✅ PASSED: Tool definition is valid

[Test 3/3] Forecast Generation Test
   ✓ Tree generation started
   ✓ Node completed: Status quo continues
   ✓ Depth 1 complete (3 nodes)
   ✅ PASSED: Generated forecast with 7 nodes

======================================================================
📊 Test Results: 3 passed, 0 failed
======================================================================
```

### Example 3: Programmatic Usage

```python
from psychohistory_tool import PsychoHistoryTool

tool = PsychoHistoryTool()

result = await tool.generate_forecast(
    event="Federal Reserve raises rates by 0.5%",
    context="High inflation environment, labor market still strong",
    timeframe="next 6 months",
    max_depth=3
)

if result['success']:
    print(f"Generated {result['total_nodes']} outcomes")
```

## Integration with Full SpoonOS

To integrate with the full SpoonOS framework:

### 1. Clone SpoonOS Core

```bash
cd ..
git clone https://github.com/XSpoonAi/spoon-core.git
cd spoon-core
```

### 2. Copy Tool to SpoonOS

```bash
cp ../PsychoHistory/spoonos/psychohistory_tool.py tools/
cp ../PsychoHistory/spoonos/config.json .
```

### 3. Install SpoonOS

```bash
pip install -r requirements.txt
```

### 4. Run with SpoonOS CLI

```bash
python -m spoon_ai.cli --agent psychohistory_forecaster
```

## Tool Definition

The tool exposes one main function to agents:

```typescript
{
  "name": "generate_forecast",
  "description": "Generate a probability tree forecast for future events...",
  "parameters": {
    "event": "string (required) - The seed event to forecast",
    "context": "string (optional) - Background context",
    "timeframe": "string (optional) - Timeframe for forecast",
    "max_depth": "integer (optional) - Tree depth 1-5, default 3"
  }
}
```

## Troubleshooting

### API Connection Failed

```
❌ API is not reachable
```

**Solution:** Start the Next.js app:
```bash
cd ..
npm run dev
```

### LLM API Key Missing

```
Error: ANTHROPIC_API_KEY not found
```

**Solution:** Add API key to `.env`:
```bash
ANTHROPIC_API_KEY=sk-ant-...
```

### Timeout Errors

```
Request timed out after 5 minutes
```

**Solution:**
- Reduce `max_depth` (tree generation takes longer for deeper trees)
- Check network connectivity
- Verify OpenRouter API key in main app's `.env.local`

### Import Errors

```
ModuleNotFoundError: No module named 'aiohttp'
```

**Solution:**
```bash
pip install -r requirements.txt
```

## Hackathon Submission

This integration demonstrates:

✅ **SpoonOS Framework Usage** - Custom MCP tool implementation
✅ **Agentic AI** - Tool calling with reasoning + action
✅ **Web3 Ready** - Architecture supports blockchain integration
✅ **Composability** - Forecasting as a service for other agents
✅ **Real-World Value** - Research-backed probability analysis

### Demo Script

1. Start PsychoHistory app: `npm run dev`
2. Start SpoonOS agent: `python run_agent.py`
3. Ask: "What are the possible outcomes if..."
4. Show generated probability tree
5. Explain: "This tool can be used by any SpoonOS agent"

### Future Enhancements

- **On-chain storage** - Save forecasts to Neo blockchain
- **NFT minting** - Mint prediction trees as NFTs
- **Payment rails** - x402 integration for paid forecasts
- **DAO voting** - Community validation of predictions
- **Prediction markets** - Integration with Web3 betting platforms

## Resources

- **SpoonOS Docs:** https://xspoonai.github.io/
- **SpoonOS GitHub:** https://github.com/XSpoonAi/spoon-core
- **PsychoHistory:** ../README.md
- **Scoop AI Hackathon:** Check Discord for updates

## License

Same as parent project (see ../LICENSE)
