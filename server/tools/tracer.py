"""Request flow tracer tool for MCP demo."""
import time
from typing import Dict, Any
from datetime import datetime


# Global request log (in production, use proper logging/observability)
REQUEST_LOG = []


def trace_request(tool_name: str, params: Dict[str, Any] = None) -> Dict:
    """
    Trace and log the flow of a request through the MCP system.
    This is a meta-tool that provides insights into MCP internals.

    Args:
        tool_name: Name of the tool being traced
        params: Parameters passed to the tool

    Returns:
        Dictionary with trace information and request flow details
    """
    timestamp = datetime.now()

    trace_info = {
        "trace_id": f"trace_{int(time.time() * 1000)}",
        "timestamp": timestamp.isoformat(),
        "tool_name": tool_name,
        "parameters": params or {},
        "flow_stages": [
            {
                "stage": 1,
                "name": "Client Request",
                "description": "User application initiates MCP tool call",
                "layer": "Application (OSI Layer 7)",
                "components": ["MCP Host", "MCP Client"],
            },
            {
                "stage": 2,
                "name": "JSON-RPC Serialization",
                "description": "Request serialized to JSON-RPC format",
                "layer": "Presentation (OSI Layer 6)",
                "components": ["JSON-RPC Encoder"],
                "example_message": {
                    "jsonrpc": "2.0",
                    "method": "tools/call",
                    "params": {
                        "name": tool_name,
                        "arguments": params or {}
                    },
                    "id": 1
                }
            },
            {
                "stage": 3,
                "name": "Session Management",
                "description": "ClientSession handles message routing",
                "layer": "Session (OSI Layer 5)",
                "components": ["ClientSession", "Message Router"],
            },
            {
                "stage": 4,
                "name": "Transport Layer",
                "description": "Message transmitted via stdio or SSE",
                "layer": "Transport (OSI Layer 4)",
                "components": ["stdio pipes OR HTTP/TCP"],
                "note": "Stdio uses process pipes, SSE uses HTTP POST + Server-Sent Events"
            },
            {
                "stage": 5,
                "name": "Server Reception",
                "description": "MCP server receives and deserializes request",
                "layer": "Application (OSI Layer 7)",
                "components": ["MCP Server", "JSON-RPC Decoder"],
            },
            {
                "stage": 6,
                "name": "Tool Execution",
                "description": f"Server executes {tool_name} tool",
                "layer": "Application (OSI Layer 7)",
                "components": ["Tool Manager", f"{tool_name} function"],
            },
            {
                "stage": 7,
                "name": "Response Generation",
                "description": "Tool result serialized to JSON-RPC response",
                "layer": "Presentation (OSI Layer 6)",
                "components": ["JSON-RPC Encoder"],
            },
            {
                "stage": 8,
                "name": "Response Transmission",
                "description": "Response sent back to client via transport",
                "layer": "Transport (OSI Layer 4)",
                "components": ["stdio pipes OR HTTP/SSE"],
            },
            {
                "stage": 9,
                "name": "Client Reception",
                "description": "Client receives and processes response",
                "layer": "Application (OSI Layer 7)",
                "components": ["MCP Client", "Response Handler"],
            },
        ],
        "osi_layer_summary": {
            "layers_involved": [
                {
                    "layer": 7,
                    "name": "Application",
                    "mcp_components": "Tool execution, MCP client/server logic"
                },
                {
                    "layer": 6,
                    "name": "Presentation",
                    "mcp_components": "JSON-RPC serialization/deserialization"
                },
                {
                    "layer": 5,
                    "name": "Session",
                    "mcp_components": "ClientSession, connection management"
                },
                {
                    "layer": 4,
                    "name": "Transport",
                    "mcp_components": "stdio (pipes) or SSE (HTTP/TCP)"
                },
                {
                    "layer": 3,
                    "name": "Network",
                    "mcp_components": "Only for SSE: IP routing (localhost or remote)"
                },
                {
                    "layer": 2,
                    "name": "Data Link",
                    "mcp_components": "Only for SSE: Ethernet frames on network interface"
                },
                {
                    "layer": 1,
                    "name": "Physical",
                    "mcp_components": "stdio: CPU/memory bus | SSE: Network cables/WiFi"
                },
            ],
            "note": "Layers 1-3 only apply to SSE transport. Stdio uses local IPC."
        },
        "total_stages": 9,
        "estimated_latency_ms": {
            "stdio_transport": "2-10ms (local IPC)",
            "sse_transport_local": "5-20ms (localhost HTTP)",
            "sse_transport_remote": "50-500ms (network dependent)"
        }
    }

    # Log this request
    REQUEST_LOG.append({
        "timestamp": timestamp.isoformat(),
        "tool_name": tool_name,
        "params": params,
    })

    # Add recent request history
    trace_info["recent_requests"] = REQUEST_LOG[-5:]  # Last 5 requests

    return trace_info
