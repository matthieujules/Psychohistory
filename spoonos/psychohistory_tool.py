"""
PsychoHistory Forecasting Tool for SpoonOS
============================================

This tool wraps the PsychoHistory probability tree generation API,
making it available as a SpoonOS MCP tool that agents can use.

The tool allows AI agents to:
- Generate probability forecasts for future events
- Conduct historical research-backed analysis
- Create branching outcome trees with probabilities
"""

import os
import json
import asyncio
from typing import Dict, List, Any, Optional
import aiohttp


class PsychoHistoryTool:
    """
    SpoonOS Tool for generating event probability forecasts.

    This tool integrates with the PsychoHistory Next.js application,
    allowing SpoonOS agents to generate probability trees by calling
    the streaming tree generation API.
    """

    def __init__(self):
        """Initialize the tool with API configuration"""
        # Get API URL from environment (default to localhost)
        self.api_url = os.getenv("PSYCHOHISTORY_API_URL", "http://localhost:3000")
        print(f"📡 PsychoHistory Tool initialized (API: {self.api_url})")

    async def generate_forecast(
        self,
        event: str,
        context: Optional[str] = None,
        timeframe: Optional[str] = None,
        max_depth: int = 3
    ) -> Dict[str, Any]:
        """
        Generate a probability tree forecast for a given event.

        This method calls the PsychoHistory streaming API and collects
        the complete tree once generation is finished.

        Args:
            event: The seed event to forecast from (e.g., "Trump wins 2024 election")
            context: Optional background context to inform the forecast
            timeframe: Optional timeframe (e.g., "next 6 months", "next year")
            max_depth: Tree depth (1-5, default 3)

        Returns:
            Dictionary containing:
                - success: Boolean indicating if forecast succeeded
                - tree: The complete probability tree data
                - summary: Human-readable summary
                - error: Error message if failed

        Example:
            >>> tool = PsychoHistoryTool()
            >>> result = await tool.generate_forecast(
            ...     event="Federal Reserve raises interest rates by 0.5%",
            ...     timeframe="next 3 months",
            ...     max_depth=2
            ... )
            >>> if result['success']:
            ...     print(f"Generated tree with {result['tree']['totalNodes']} nodes")
        """

        # Build request payload
        payload = {
            "event": event,
            "maxDepth": max_depth
        }

        if context:
            payload["context"] = context
        if timeframe:
            payload["timeframe"] = timeframe

        print(f"\n🔮 Generating forecast for: {event[:60]}...")
        print(f"   Depth: {max_depth}, Timeframe: {timeframe or 'auto'}")

        try:
            # Call streaming API
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.api_url}/api/generate-tree/stream",
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=aiohttp.ClientTimeout(total=300)  # 5 min timeout
                ) as response:

                    if response.status != 200:
                        error_text = await response.text()
                        return {
                            "error": f"API returned status {response.status}: {error_text}",
                            "success": False
                        }

                    # Collect SSE events
                    tree_data = None
                    total_nodes = 0
                    events_received = []

                    async for line in response.content:
                        line = line.decode('utf-8').strip()

                        if line.startswith('data: '):
                            try:
                                data = json.loads(line[6:])
                                event_type = data.get('type')
                                events_received.append(event_type)

                                # Track progress
                                if event_type == 'tree_started':
                                    print(f"   ✓ Tree generation started")
                                elif event_type == 'node_completed':
                                    total_nodes += 1
                                    node_event = data['data']['node']['event']
                                    print(f"   ✓ Node completed: {node_event[:50]}...")
                                elif event_type == 'depth_completed':
                                    depth = data['data']['depth']
                                    nodes = data['data']['nodesProcessed']
                                    print(f"   ✓ Depth {depth} complete ({nodes} nodes)")
                                elif event_type == 'tree_completed':
                                    tree_data = data['data']
                                    print(f"   ✅ Tree generation complete!")
                                    break
                                elif event_type == 'error':
                                    error_msg = data['data']['message']
                                    print(f"   ❌ Error during generation: {error_msg}")
                                    return {
                                        "error": error_msg,
                                        "success": False,
                                        "events_received": events_received
                                    }

                            except json.JSONDecodeError as e:
                                print(f"   ⚠️  Failed to parse event: {e}")
                                continue

                    if tree_data:
                        return {
                            "success": True,
                            "tree": tree_data,
                            "total_nodes": tree_data.get('totalNodes', total_nodes),
                            "duration_ms": tree_data.get('duration', 0),
                            "summary": f"Generated {tree_data.get('totalNodes', total_nodes)}-node forecast tree for: {event}",
                            "events_received": events_received
                        }
                    else:
                        return {
                            "error": "Tree generation did not complete successfully",
                            "success": False,
                            "events_received": events_received
                        }

        except asyncio.TimeoutError:
            return {
                "error": "Request timed out after 5 minutes",
                "success": False
            }
        except aiohttp.ClientError as e:
            return {
                "error": f"Network error: {str(e)}",
                "success": False
            }
        except Exception as e:
            return {
                "error": f"Unexpected error: {str(e)}",
                "success": False
            }

    def get_tool_definition(self) -> Dict[str, Any]:
        """
        Return tool definition for SpoonOS MCP integration.

        This defines how the tool appears to SpoonOS agents,
        including its name, description, and parameter schema.

        Returns:
            Dictionary with OpenAI function calling format schema
        """
        return {
            "name": "generate_forecast",
            "description": (
                "Generate a probability tree forecast for future events. "
                "Uses historical research and agentic analysis to predict "
                "possible outcomes with probabilities. Best for analyzing "
                "political, economic, technological, or geopolitical events."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "event": {
                        "type": "string",
                        "description": (
                            "The seed event to forecast from. Should be specific "
                            "and measurable (e.g., 'Trump wins 2024 election', "
                            "'Federal Reserve cuts rates by 0.25%')"
                        )
                    },
                    "context": {
                        "type": "string",
                        "description": (
                            "Optional background context to inform the forecast. "
                            "Include relevant details like current conditions, "
                            "historical precedents, or key stakeholders."
                        )
                    },
                    "timeframe": {
                        "type": "string",
                        "description": (
                            "Optional timeframe for the forecast "
                            "(e.g., 'next 6 months', 'next year', 'Q1 2025')"
                        )
                    },
                    "max_depth": {
                        "type": "integer",
                        "description": (
                            "Tree depth: how many levels of consequences to explore. "
                            "Range 1-5, default 3. Higher depth = more outcomes but slower."
                        ),
                        "default": 3,
                        "minimum": 1,
                        "maximum": 5
                    }
                },
                "required": ["event"]
            }
        }

    async def test_connection(self) -> bool:
        """
        Test if the PsychoHistory API is reachable.

        Returns:
            True if API is accessible, False otherwise
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    self.api_url,
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    return response.status in [200, 404]  # 404 is fine, means server is up
        except Exception as e:
            print(f"❌ Connection test failed: {e}")
            return False


# Example usage
async def main():
    """Example usage of the PsychoHistory tool"""
    print("=" * 60)
    print("PsychoHistory Tool - SpoonOS Integration Example")
    print("=" * 60)

    # Initialize tool
    tool = PsychoHistoryTool()

    # Test connection
    print("\n1️⃣  Testing API connection...")
    is_connected = await tool.test_connection()
    if is_connected:
        print("   ✅ API is reachable")
    else:
        print("   ❌ API is not reachable - is Next.js app running?")
        print("   Run: npm run dev")
        return

    # Get tool definition
    print("\n2️⃣  Tool Definition:")
    definition = tool.get_tool_definition()
    print(f"   Name: {definition['name']}")
    print(f"   Description: {definition['description'][:80]}...")
    print(f"   Required params: {definition['parameters']['required']}")

    # Generate forecast
    print("\n3️⃣  Generating test forecast...")
    result = await tool.generate_forecast(
        event="OpenAI releases GPT-5",
        context="Major LLM advancement expected in 2025",
        timeframe="next 12 months",
        max_depth=2
    )

    if result.get("success"):
        print(f"\n✅ SUCCESS!")
        print(f"   Summary: {result['summary']}")
        print(f"   Total nodes: {result['total_nodes']}")
        print(f"   Duration: {result['duration_ms']}ms")
    else:
        print(f"\n❌ FAILED!")
        print(f"   Error: {result.get('error')}")


if __name__ == "__main__":
    asyncio.run(main())
