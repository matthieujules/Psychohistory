"""
PsychoHistory SpoonOS Agent Runner
===================================

This script demonstrates the SpoonOS integration with PsychoHistory.
It can be run standalone to test the forecasting tool, or integrated
with the full SpoonOS framework for agentic workflows.

Usage:
    python run_agent.py              # Run interactive demo
    python run_agent.py --test       # Run automated tests
    python run_agent.py --forecast "event description"  # Generate specific forecast
"""

import asyncio
import os
import sys
import argparse
from typing import Dict
from dotenv import load_dotenv
from psychohistory_tool import PsychoHistoryTool


class PsychoHistoryAgent:
    """
    Simple agent wrapper for PsychoHistory forecasting.

    This demonstrates how to use the tool in an agentic context.
    For full SpoonOS integration, this would be replaced with
    SpoonReactMCP or other SpoonOS agent classes.
    """

    def __init__(self):
        """Initialize the agent with the forecasting tool"""
        self.tool = PsychoHistoryTool()
        self.conversation_history = []

    async def process_query(self, query: str) -> str:
        """
        Process a user query and generate a forecast.

        Args:
            query: Natural language query about future events

        Returns:
            Formatted response with forecast results
        """
        print(f"\n🤖 Agent received query: {query}")

        # Simple keyword detection (in full SpoonOS, LLM would decide when to use tool)
        forecast_keywords = ['forecast', 'predict', 'what if', 'outcome', 'future', 'will', 'happen']

        if any(keyword in query.lower() for keyword in forecast_keywords):
            # Extract event from query (simplified - real agent would use LLM)
            event = query.replace('forecast', '').replace('predict', '').replace('what if', '').strip()
            event = event.rstrip('?').strip()

            print(f"🔮 Generating forecast for extracted event: {event}")

            # Generate forecast
            result = await self.tool.generate_forecast(
                event=event,
                max_depth=3
            )

            if result.get('success'):
                return self.format_success_response(result)
            else:
                return self.format_error_response(result)
        else:
            return "I can help you forecast future events! Ask me about possible outcomes for political, economic, or technological developments."

    def format_success_response(self, result: Dict) -> str:
        """Format successful forecast into readable response"""
        summary = result.get('summary', '')
        total_nodes = result.get('total_nodes', 0)
        duration = result.get('duration_ms', 0)

        response = f"""
✅ Forecast Generated Successfully!

{summary}

📊 Statistics:
   • Total outcome nodes: {total_nodes}
   • Generation time: {duration / 1000:.2f}s
   • Tree depth: 3 levels

The probability tree explores multiple branching scenarios based on historical research.
Each node represents a possible future event with associated probability and justification.

💡 Tip: For detailed visualization, open the PsychoHistory web interface at http://localhost:3000
"""
        return response

    def format_error_response(self, result: Dict) -> str:
        """Format error into readable response"""
        error = result.get('error', 'Unknown error')
        return f"""
❌ Forecast Generation Failed

Error: {error}

🔧 Troubleshooting:
   • Ensure Next.js app is running: npm run dev
   • Check API URL in .env: PSYCHOHISTORY_API_URL
   • Verify OpenRouter API key is configured
   • Check network connectivity
"""


async def run_interactive_demo():
    """Run interactive demo mode"""
    print("=" * 70)
    print("🔮 PsychoHistory SpoonOS Agent - Interactive Demo")
    print("=" * 70)
    print("\nThis agent can generate probability forecasts for future events.")
    print("Type 'exit' or 'quit' to stop.\n")

    agent = PsychoHistoryAgent()

    # Test examples
    examples = [
        "What if the Federal Reserve raises rates by 0.5%?",
        "Forecast the outcome of OpenAI releasing GPT-5",
        "What could happen if China invades Taiwan?"
    ]

    print("💡 Example queries:")
    for i, example in enumerate(examples, 1):
        print(f"   {i}. {example}")
    print()

    while True:
        try:
            query = input("You: ").strip()

            if query.lower() in ['exit', 'quit', 'q']:
                print("\n👋 Goodbye!")
                break

            if not query:
                continue

            response = await agent.process_query(query)
            print(f"\n{response}\n")

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


async def run_test_suite():
    """Run automated test suite"""
    print("=" * 70)
    print("🧪 PsychoHistory SpoonOS Integration - Test Suite")
    print("=" * 70)

    tool = PsychoHistoryTool()
    tests_passed = 0
    tests_failed = 0

    # Test 1: Connection
    print("\n[Test 1/3] API Connection Test")
    is_connected = await tool.test_connection()
    if is_connected:
        print("   ✅ PASSED: API is reachable")
        tests_passed += 1
    else:
        print("   ❌ FAILED: API is not reachable")
        tests_failed += 1

    # Test 2: Tool Definition
    print("\n[Test 2/3] Tool Definition Test")
    try:
        definition = tool.get_tool_definition()
        assert 'name' in definition
        assert 'description' in definition
        assert 'parameters' in definition
        assert definition['name'] == 'generate_forecast'
        print("   ✅ PASSED: Tool definition is valid")
        tests_passed += 1
    except Exception as e:
        print(f"   ❌ FAILED: {e}")
        tests_failed += 1

    # Test 3: Forecast Generation
    print("\n[Test 3/3] Forecast Generation Test")
    if is_connected:
        try:
            result = await tool.generate_forecast(
                event="Test event for SpoonOS integration",
                max_depth=2
            )
            if result.get('success'):
                print(f"   ✅ PASSED: Generated forecast with {result.get('total_nodes', 0)} nodes")
                tests_passed += 1
            else:
                print(f"   ❌ FAILED: {result.get('error')}")
                tests_failed += 1
        except Exception as e:
            print(f"   ❌ FAILED: {e}")
            tests_failed += 1
    else:
        print("   ⏭️  SKIPPED: API not reachable")

    # Summary
    print("\n" + "=" * 70)
    print(f"📊 Test Results: {tests_passed} passed, {tests_failed} failed")
    print("=" * 70)

    return tests_failed == 0


async def generate_specific_forecast(event: str):
    """Generate a forecast for a specific event"""
    print("=" * 70)
    print("🔮 PsychoHistory SpoonOS Agent - Single Forecast")
    print("=" * 70)

    tool = PsychoHistoryTool()

    print(f"\n📝 Event: {event}")
    print("⏳ Generating forecast...\n")

    result = await tool.generate_forecast(
        event=event,
        max_depth=3
    )

    if result.get('success'):
        print("\n" + "=" * 70)
        print("✅ SUCCESS")
        print("=" * 70)
        print(f"Summary: {result['summary']}")
        print(f"Total nodes: {result['total_nodes']}")
        print(f"Duration: {result['duration_ms'] / 1000:.2f}s")
        print("\n💡 Open http://localhost:3000 to visualize the tree")
    else:
        print("\n" + "=" * 70)
        print("❌ FAILED")
        print("=" * 70)
        print(f"Error: {result['error']}")


async def main():
    """Main entry point"""
    # Load environment variables
    load_dotenv()

    # Parse arguments
    parser = argparse.ArgumentParser(
        description='PsychoHistory SpoonOS Agent Runner'
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Run automated test suite'
    )
    parser.add_argument(
        '--forecast',
        type=str,
        help='Generate forecast for specific event'
    )

    args = parser.parse_args()

    if args.test:
        success = await run_test_suite()
        sys.exit(0 if success else 1)
    elif args.forecast:
        await generate_specific_forecast(args.forecast)
    else:
        await run_interactive_demo()


if __name__ == "__main__":
    asyncio.run(main())
