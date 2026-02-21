"""
MCP Client with SSE Transport
Demonstrates remote MCP communication with full visualization
"""
import asyncio
import sys
import os
from pathlib import Path

# Add client directory to path for imports
client_dir = Path(__file__).parent
if str(client_dir) not in sys.path:
    sys.path.insert(0, str(client_dir))

from mcp import ClientSession
from mcp.client.sse import sse_client
from visualizer.packet_inspector import PacketInspector
from visualizer.osi_mapper import OSIMapper
from visualizer.flow_diagram import FlowDiagram
from utils.logger import Logger
from utils.colors import Colors, colorize, bold


async def main():
    """Main client function."""
    logger = Logger("SSE-CLIENT")
    inspector = PacketInspector()
    osi = OSIMapper()
    flow = FlowDiagram()

    # Get server URL from environment or use default
    server_url = os.getenv("MCP_SERVER_URL", "http://localhost:8050")

    # Display banner
    print("\n")
    print(bold(colorize("=" * 65, Colors.HEADER)))
    print(bold(colorize("     MCP DATA FLOW VISUALIZER - SSE TRANSPORT", Colors.HEADER)))
    print(bold(colorize("=" * 65, Colors.HEADER)))
    print("\n")

    # Show OSI layer stack for SSE
    osi.display_layer_stack("sse")

    logger.header("Connecting to Remote MCP Server")
    logger.info(f"Server URL: {colorize(server_url, Colors.CYAN)}")

    flow.start_timing()

    try:
        sse_url = f"{server_url}/sse"
        logger.info(f"Connecting to {sse_url}...")

        async with sse_client(sse_url) as (read, write):
            flow.add_timing("Connected to server")
            logger.success("Connected to server via SSE")

            async with ClientSession(read, write) as session:
                flow.add_timing("Session created")
                logger.info("ClientSession created")

                # Initialize session
                logger.info("Initializing MCP session...")
                await session.initialize()
                flow.add_timing("Session initialized")
                logger.success("MCP session initialized")

                # List available tools
                logger.section("Discovering Available Tools")
                tools_result = await session.list_tools()
                flow.add_timing("Tools listed")

                logger.info(f"Found {len(tools_result.tools)} tools:")
                for tool in tools_result.tools:
                    logger.info(f"  • {colorize(tool.name, Colors.GREEN)}: {tool.description[:60]}...")

                # Display flow diagram
                flow.display_flow("sse")

                # Demo 1: Weather Simulation
                logger.section("Demo 1: Weather Simulation (Tokyo)")
                logger.info("Calling weather tool for Tokyo, 5 days...")

                # Prepare request
                request_packet = {
                    "jsonrpc": "2.0",
                    "method": "tools/call",
                    "params": {
                        "name": "weather",
                        "arguments": {"city": "Tokyo", "days": 5}
                    },
                    "id": 1
                }

                inspector.inspect_request(request_packet, "sse")

                # Call tool
                result = await session.call_tool("weather", arguments={"city": "Tokyo", "days": 5})
                flow.add_timing("Weather complete")

                # Display response
                response_packet = {
                    "jsonrpc": "2.0",
                    "result": result.content[0].text if result.content else {},
                    "id": 1
                }

                inspector.inspect_response(response_packet, "sse")

                # Parse and display weather
                import json
                weather_data = json.loads(result.content[0].text)
                logger.success(f"Weather for {weather_data['city']}:")
                for day in weather_data['forecast'][:5]:
                    logger.info(f"  {day['icon']} {day['day_of_week']}: {day['condition']}, {day['temperature_c']}°C, {day['precipitation_chance']}% rain")

                # Demo 2: Encryption with ROT13
                logger.section("Demo 2: ROT13 Encryption")
                message = "MCP is fascinating!"
                logger.info(f"Encrypting with ROT13: '{message}'")

                # Encrypt
                result = await session.call_tool("encrypt", arguments={
                    "message": message,
                    "method": "rot13"
                })
                flow.add_timing("ROT13 complete")

                encrypt_data = json.loads(result.content[0].text)
                encrypted_msg = encrypt_data['encrypted_message']
                logger.success(f"Encrypted: {colorize(encrypted_msg, Colors.YELLOW)}")

                # ROT13 is self-inverse, so decrypt with same method
                result = await session.call_tool("decrypt", arguments={
                    "encrypted": encrypted_msg,
                    "method": "rot13"
                })

                decrypt_data = json.loads(result.content[0].text)
                logger.success(f"Decrypted: {colorize(decrypt_data['decrypted_message'], Colors.GREEN)}")

                # Demo 3: ASCII Art (bigger text)
                logger.section("Demo 3: ASCII Art with Big Font")
                logger.info("Generating ASCII art for 'DEMO'...")

                result = await session.call_tool("ascii_art", arguments={
                    "text": "DEMO",
                    "style": "big"
                })
                flow.add_timing("ASCII art complete")

                art_data = json.loads(result.content[0].text)
                logger.success("Generated ASCII art:")
                print(colorize(art_data['ascii_art'], Colors.BRIGHT_MAGENTA))

                # Demo 4: Full System Stats
                logger.section("Demo 4: Complete System Statistics")
                logger.info("Fetching all system stats...")

                result = await session.call_tool("system_stats", arguments={
                    "metrics": ["all"]
                })
                flow.add_timing("System stats complete")

                stats_data = json.loads(result.content[0].text)
                logger.success("System Statistics:")

                for metric_name, metric_data in stats_data['metrics'].items():
                    if metric_name == "cpu":
                        logger.info(f"  🖥️  CPU: {metric_data['usage_percent']:.1f}% ({metric_data['count_logical']} cores) {metric_data['status']}")
                    elif metric_name == "memory":
                        logger.info(f"  💾 Memory: {metric_data['percent']:.1f}% ({metric_data['used_gb']:.1f}GB / {metric_data['total_gb']:.1f}GB) {metric_data['status']}")
                    elif metric_name == "disk":
                        logger.info(f"  💿 Disk: {metric_data['percent']:.1f}% ({metric_data['used_gb']:.1f}GB / {metric_data['total_gb']:.1f}GB) {metric_data['status']}")
                    elif metric_name == "network":
                        logger.info(f"  🌐 Network: Sent {metric_data['bytes_sent_mb']:.1f}MB, Recv {metric_data['bytes_recv_mb']:.1f}MB")

                # Demo 5: Request Tracer (show network layers)
                logger.section("Demo 5: Request Flow with Network Layers")
                logger.info("Tracing SSE request flow through all OSI layers...")

                result = await session.call_tool("trace", arguments={
                    "tool_name": "weather",
                    "params": {"city": "Tokyo"}
                })
                flow.add_timing("Trace complete")

                trace_data = json.loads(result.content[0].text)
                logger.success(f"Trace ID: {trace_data['trace_id']}")
                logger.info("Complete OSI layer stack:")
                for layer in trace_data['osi_layer_summary']['layers_involved']:
                    layer_num = layer['layer']
                    layer_name = layer['name']
                    components = layer['mcp_components']
                    logger.info(f"  Layer {layer_num} ({layer_name}): {components}")

                # Display timing waterfall
                flow.display_waterfall()

                # Network-specific explanation
                logger.section("SSE Transport: Network Stack Deep Dive")
                logger.info("Unlike stdio, SSE uses the full OSI network stack:")
                logger.info("  • Layer 7: MCP protocol and tool execution")
                logger.info("  • Layer 6: JSON-RPC serialization")
                logger.info("  • Layer 5: HTTP session management")
                logger.info("  • Layer 4: TCP ensures reliable delivery")
                logger.info("  • Layer 3: IP handles routing (even on localhost!)")
                logger.info("  • Layer 2: Ethernet frames on network interface")
                logger.info("  • Layer 1: Physical layer (loopback or NIC)")

                # Final summary
                logger.header("Session Complete")
                logger.success("All SSE demos completed successfully!")
                logger.info(f"Total tools called: {len(flow.timings) - 1}")
                logger.info(f"Server: {server_url}")

                # Show OSI comparison
                osi.display_comparison()

    except ConnectionRefusedError:
        logger.error(f"Could not connect to server at {server_url}")
        logger.error("Make sure the server is running:")
        logger.error(f"  python server/server.py --transport sse")
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
