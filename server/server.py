"""
MCP Data Flow Visualizer Server

A fascinating MCP server demonstrating rich tools and data flow visualization.
Supports both stdio and SSE transports.
"""
import sys
import argparse
from mcp.server.fastmcp import FastMCP

# Import all tools
from tools.weather import simulate_weather
from tools.crypto import encrypt_message, decrypt_message
from tools.ascii_art import generate_ascii_art
from tools.system_stats import get_system_stats
from tools.tracer import trace_request


# Create MCP server
mcp = FastMCP(
    name="DataFlow Visualizer Server",
    host="0.0.0.0",  # Listen on all interfaces (for SSE)
    port=8050,        # Default port for SSE
)


# Register all tools
@mcp.tool()
def weather(city: str, days: int = 3) -> dict:
    """
    Generate realistic weather forecasts for a city.

    Args:
        city: City name (e.g., "London", "New York", "Tokyo", "Sydney", "Paris", "Moscow", "Dubai")
        days: Number of days to forecast (1-7, default: 3)

    Returns:
        Detailed weather forecast with temperature, conditions, humidity, and more
    """
    return simulate_weather(city, days)


@mcp.tool()
def encrypt(message: str, method: str = "caesar", key: int = 3) -> dict:
    """
    Encrypt a message using various cipher methods.

    Args:
        message: The text to encrypt
        method: Encryption method - "caesar", "rot13", "base64", or "xor" (default: "caesar")
        key: Encryption key for caesar and xor methods (default: 3)

    Returns:
        Encrypted message with metadata including hex dump
    """
    return encrypt_message(message, method, key)


@mcp.tool()
def decrypt(encrypted: str, method: str = "caesar", key: int = 3) -> dict:
    """
    Decrypt a message using various cipher methods.

    Args:
        encrypted: The encrypted text to decrypt
        method: Decryption method - "caesar", "rot13", "base64", or "xor" (default: "caesar")
        key: Decryption key for caesar and xor methods (default: 3)

    Returns:
        Decrypted message with metadata
    """
    return decrypt_message(encrypted, method, key)


@mcp.tool()
def ascii_art(text: str, style: str = "standard") -> dict:
    """
    Generate ASCII art from text.

    Args:
        text: Text to convert to ASCII art (max 20 characters)
        style: Font style - "standard", "banner", "big", "block", or "simple" (default: "standard")

    Returns:
        ASCII art with metadata (width, height, size)
    """
    return generate_ascii_art(text, style)


@mcp.tool()
def system_stats(metrics: list[str] = None) -> dict:
    """
    Get real-time system statistics.

    Args:
        metrics: List of metrics to retrieve. Options: "cpu", "memory", "disk", "network", "system", "all"
                If not provided, returns all metrics.

    Returns:
        System statistics including CPU, memory, disk, network usage
    """
    if metrics is None:
        metrics = ["all"]
    return get_system_stats(metrics)


@mcp.tool()
def trace(tool_name: str, params: dict = None) -> dict:
    """
    Trace the flow of a request through the MCP system (meta-tool).
    Provides educational insights into MCP architecture and OSI layers.

    Args:
        tool_name: Name of the tool to trace
        params: Parameters that would be passed to the tool

    Returns:
        Detailed trace showing request flow through all stages and OSI layers
    """
    if params is None:
        params = {}
    return trace_request(tool_name, params)


def main():
    """Main entry point for the server."""
    parser = argparse.ArgumentParser(
        description="MCP Data Flow Visualizer Server"
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default="stdio",
        help="Transport mechanism (default: stdio)"
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host to bind to for SSE transport (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8050,
        help="Port to bind to for SSE transport (default: 8050)"
    )

    args = parser.parse_args()

    # Update host and port if provided
    if args.transport == "sse":
        mcp.host = args.host
        mcp.port = args.port
        print(f"🚀 Starting MCP server on {args.host}:{args.port} (SSE transport)", file=sys.stderr)
        print(f"📡 Server URL: http://{args.host}:{args.port}/sse", file=sys.stderr)
    else:
        print("🚀 Starting MCP server with stdio transport", file=sys.stderr)

    print(f"🔧 Registered {len(mcp._tool_manager._tools)} tools:", file=sys.stderr)
    for tool_name in mcp._tool_manager._tools.keys():
        print(f"   • {tool_name}", file=sys.stderr)
    print("", file=sys.stderr)

    # Run the server
    mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
