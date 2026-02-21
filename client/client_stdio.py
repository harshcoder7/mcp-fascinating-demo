"""
MCP Client with Stdio Transport
Demonstrates MCP communication with full visualization
"""
import asyncio
import sys
import os
from pathlib import Path

# Add client directory to path for imports
client_dir = Path(__file__).parent
if str(client_dir) not in sys.path:
    sys.path.insert(0, str(client_dir))

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from visualizer.packet_inspector import PacketInspector
from visualizer.osi_mapper import OSIMapper
from visualizer.flow_diagram import FlowDiagram
from utils.logger import Logger
from utils.colors import Colors, colorize, bold


async def main():
    """Main client function."""
    logger = Logger("STDIO-CLIENT")
    inspector = PacketInspector()
    osi = OSIMapper()
    flow = FlowDiagram()

    # Display banner
    print("\n")
    print(bold(colorize("=" * 65, Colors.HEADER)))
    print(bold(colorize("     MCP DATA FLOW VISUALIZER - STDIO TRANSPORT", Colors.HEADER)))
    print(bold(colorize("=" * 65, Colors.HEADER)))
    print("\n")

    # Show OSI layer stack for stdio
    osi.display_layer_stack("stdio")

    logger.header("Connecting to MCP Server")

    # Server path
    server_path = Path(__file__).parent.parent / "server" / "server.py"

    if not server_path.exists():
        logger.error(f"Server not found at: {server_path}")
        return

    logger.info(f"Server path: {server_path}")

    # Server parameters for stdio
    server_params = StdioServerParameters(
        command="python",
        args=[str(server_path), "--transport", "stdio"],
        env=None,
    )

    logger.info("Starting server process...")
    flow.start_timing()

    try:
        async with stdio_client(server_params) as (read, write):
            flow.add_timing("Server started")
            logger.success("Server process started")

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
                flow.display_flow("stdio")

                # Demo 1: Weather Simulation
                logger.section("Demo 1: Weather Simulation")
                logger.info("Calling weather tool for London, 3 days...")

                # Prepare request
                request_packet = {
                    "jsonrpc": "2.0",
                    "method": "tools/call",
                    "params": {
                        "name": "weather",
                        "arguments": {"city": "London", "days": 3}
                    },
                    "id": 1
                }

                inspector.inspect_request(request_packet, "stdio")

                # Call tool
                result = await session.call_tool("weather", arguments={"city": "London", "days": 3})
                flow.add_timing("Weather complete")

                # Display response
                response_packet = {
                    "jsonrpc": "2.0",
                    "result": result.content[0].text if result.content else {},
                    "id": 1
                }

                inspector.inspect_response(response_packet, "stdio")

                # Parse and display weather
                import json
                weather_data = json.loads(result.content[0].text)
                logger.success(f"Weather for {weather_data['city']}:")
                for day in weather_data['forecast'][:3]:
                    logger.info(f"  {day['icon']} {day['day_of_week']}: {day['condition']}, {day['temperature_c']}°C")

                # Demo 2: Encryption/Decryption
                logger.section("Demo 2: Encryption/Decryption")
                message = "Hello MCP!"
                logger.info(f"Encrypting message: '{message}'")

                # Encrypt
                result = await session.call_tool("encrypt", arguments={
                    "message": message,
                    "method": "caesar",
                    "key": 5
                })
                flow.add_timing("Encryption complete")

                encrypt_data = json.loads(result.content[0].text)
                encrypted_msg = encrypt_data['encrypted_message']
                logger.success(f"Encrypted: {colorize(encrypted_msg, Colors.YELLOW)}")

                # Show hex dump
                inspector.display_hex_dump(encrypted_msg, max_bytes=64)

                # Decrypt
                logger.info("Decrypting message...")
                result = await session.call_tool("decrypt", arguments={
                    "encrypted": encrypted_msg,
                    "method": "caesar",
                    "key": 5
                })
                flow.add_timing("Decryption complete")

                decrypt_data = json.loads(result.content[0].text)
                decrypted_msg = decrypt_data['decrypted_message']
                logger.success(f"Decrypted: {colorize(decrypted_msg, Colors.GREEN)}")

                # Demo 3: ASCII Art
                logger.section("Demo 3: ASCII Art Generation")
                logger.info("Generating ASCII art for 'MCP'...")

                result = await session.call_tool("ascii_art", arguments={
                    "text": "MCP",
                    "style": "standard"
                })
                flow.add_timing("ASCII art complete")

                art_data = json.loads(result.content[0].text)
                logger.success("Generated ASCII art:")
                print(colorize(art_data['ascii_art'], Colors.BRIGHT_CYAN))

                # Demo 4: System Stats
                logger.section("Demo 4: System Statistics")
                logger.info("Fetching system stats...")

                result = await session.call_tool("system_stats", arguments={
                    "metrics": ["cpu", "memory"]
                })
                flow.add_timing("System stats complete")

                stats_data = json.loads(result.content[0].text)
                logger.success("System Statistics:")
                if "cpu" in stats_data['metrics']:
                    cpu = stats_data['metrics']['cpu']
                    logger.info(f"  CPU: {cpu['usage_percent']:.1f}% {cpu['status']}")
                if "memory" in stats_data['metrics']:
                    mem = stats_data['metrics']['memory']
                    logger.info(f"  Memory: {mem['percent']:.1f}% ({mem['used_gb']:.1f}GB / {mem['total_gb']:.1f}GB) {mem['status']}")

                # Demo 5: Request Tracer
                logger.section("Demo 5: Request Flow Tracer")
                logger.info("Tracing MCP request flow...")

                result = await session.call_tool("trace", arguments={
                    "tool_name": "weather",
                    "params": {"city": "London"}
                })
                flow.add_timing("Trace complete")

                trace_data = json.loads(result.content[0].text)
                logger.success(f"Trace ID: {trace_data['trace_id']}")
                logger.info(f"Total flow stages: {trace_data['total_stages']}")
                logger.info("OSI layers involved:")
                for layer in trace_data['osi_layer_summary']['layers_involved'][:4]:  # Show top 4
                    logger.info(f"  Layer {layer['layer']}: {layer['name']} - {layer['mcp_components'][:50]}...")

                # Display timing waterfall
                flow.display_waterfall()

                # Final summary
                logger.header("Session Complete")
                logger.success("All demos completed successfully!")
                logger.info(f"Total tools called: {len(flow.timings) - 1}")

                # Show OSI comparison
                osi.display_comparison()

    except Exception as e:
        logger.error(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
