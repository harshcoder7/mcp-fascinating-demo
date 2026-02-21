"""OSI Layer mapper for MCP operations."""
from typing import Literal
import sys
from pathlib import Path

# Ensure utils is importable
if str(Path(__file__).parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.colors import Colors, colorize, bold


TransportType = Literal["stdio", "sse"]


class OSIMapper:
    """Maps MCP operations to OSI 7-layer model."""

    # OSI Layer definitions for MCP
    OSI_LAYERS = {
        7: {
            "name": "Application",
            "stdio": "MCP tool execution, client/server logic",
            "sse": "MCP tool execution, client/server logic",
            "active_stdio": True,
            "active_sse": True,
        },
        6: {
            "name": "Presentation",
            "stdio": "JSON-RPC serialization/deserialization",
            "sse": "JSON-RPC serialization/deserialization",
            "active_stdio": True,
            "active_sse": True,
        },
        5: {
            "name": "Session",
            "stdio": "ClientSession, connection management",
            "sse": "ClientSession, HTTP session management",
            "active_stdio": True,
            "active_sse": True,
        },
        4: {
            "name": "Transport",
            "stdio": "Process pipes (stdin/stdout streams)",
            "sse": "TCP connection, HTTP protocol",
            "active_stdio": True,
            "active_sse": True,
        },
        3: {
            "name": "Network",
            "stdio": "N/A - Local process communication",
            "sse": "IP addressing and routing (localhost or remote)",
            "active_stdio": False,
            "active_sse": True,
        },
        2: {
            "name": "Data Link",
            "stdio": "N/A - Local process communication",
            "sse": "Ethernet frames on network interface (loopback or NIC)",
            "active_stdio": False,
            "active_sse": True,
        },
        1: {
            "name": "Physical",
            "stdio": "CPU and memory bus (in-process)",
            "sse": "Network hardware (loopback device or physical NIC)",
            "active_stdio": False,
            "active_sse": True,
        },
    }

    def display_layer_stack(self, transport: TransportType):
        """Display OSI layer stack for given transport."""
        print()
        print(bold(colorize(f"OSI 7-Layer Model - {transport.upper()} Transport", Colors.HEADER)))
        print()

        # Display layers from top to bottom
        for layer_num in range(7, 0, -1):
            layer = self.OSI_LAYERS[layer_num]
            active_key = f"active_{transport}"
            is_active = layer[active_key]
            description = layer[transport]

            # Color based on whether layer is active
            if is_active:
                layer_color = Colors.BRIGHT_GREEN
                status = "[*]"
            else:
                layer_color = Colors.GRAY
                status = "[ ]"
                description = colorize(description, Colors.DIM)

            # Build layer display
            layer_name = f"Layer {layer_num}: {layer['name']}"
            print(f"{colorize(status, layer_color)} {colorize(layer_name.ljust(30), layer_color)} | {description}")

        print()

    def display_comparison(self):
        """Display side-by-side comparison of stdio vs SSE transports."""
        print()
        print(bold(colorize("OSI Layer Comparison: STDIO vs SSE", Colors.HEADER)))
        print()

        # Table header
        header = f"{'Layer':<18} | {'STDIO Transport':<40} | {'SSE Transport':<40}"
        print(colorize(header, Colors.BOLD))
        print(colorize("-" * 105, Colors.GRAY))

        # Display each layer
        for layer_num in range(7, 0, -1):
            layer = self.OSI_LAYERS[layer_num]
            layer_name = f"{layer_num}. {layer['name']}"

            stdio_desc = layer["stdio"]
            sse_desc = layer["sse"]

            # Color inactive layers
            stdio_active = layer["active_stdio"]
            sse_active = layer["active_sse"]

            if not stdio_active:
                stdio_desc = colorize(stdio_desc, Colors.DIM)
            if not sse_active:
                sse_desc = colorize(sse_desc, Colors.DIM)

            # Truncate descriptions if too long
            if len(stdio_desc) > 40:
                stdio_desc = stdio_desc[:37] + "..."
            if len(sse_desc) > 40:
                sse_desc = sse_desc[:37] + "..."

            print(f"{colorize(layer_name, Colors.CYAN):<27} | {stdio_desc:<49} | {sse_desc}")

        print()

        # Key points
        print(bold(colorize("Key Differences:", Colors.YELLOW)))
        print(f"  • {colorize('Stdio', Colors.BLUE)}: Layers 1-3 are N/A (local process communication via pipes)")
        print(f"  • {colorize('SSE', Colors.GREEN)}: All 7 layers active (full network stack via HTTP)")
        print(f"  • {colorize('Stdio', Colors.BLUE)}: Lower latency but only works locally")
        print(f"  • {colorize('SSE', Colors.GREEN)}: Higher latency but works across network")
        print()

    def explain_layer_activity(self, layer_num: int, transport: TransportType, operation: str):
        """Explain what happens at a specific layer during an operation."""
        if layer_num not in self.OSI_LAYERS:
            return

        layer = self.OSI_LAYERS[layer_num]
        is_active = layer[f"active_{transport}"]

        print()
        print(colorize(f"Layer {layer_num}: {layer['name']}", Colors.BOLD))

        if is_active:
            print(colorize(f"Status: ACTIVE ●", Colors.GREEN))
            print(f"Activity: {layer[transport]}")

            # Provide operation-specific details
            if operation == "request":
                self._explain_request_activity(layer_num, transport)
            elif operation == "response":
                self._explain_response_activity(layer_num, transport)
        else:
            print(colorize(f"Status: INACTIVE [ ]", Colors.GRAY))
            print(colorize(f"This layer is not used in {transport} transport", Colors.DIM))

        print()

    def _explain_request_activity(self, layer_num: int, transport: str):
        """Explain what happens during a request at this layer."""
        activities = {
            7: "Client invokes MCP tool via ClientSession.call_tool()",
            6: "Tool call is serialized to JSON-RPC format",
            5: "ClientSession manages message routing and connection state",
            4: f"Message transmitted via {'stdin pipe' if transport == 'stdio' else 'HTTP POST request'}",
            3: "IP packet routing to destination" if transport == "sse" else None,
            2: "Ethernet frame creation for network transmission" if transport == "sse" else None,
            1: f"{'Physical signals on CPU/memory bus' if transport == 'stdio' else 'Electrical/optical signals on network interface'}",
        }

        activity = activities.get(layer_num)
        if activity:
            print(f"→ {activity}")

    def _explain_response_activity(self, layer_num: int, transport: str):
        """Explain what happens during a response at this layer."""
        activities = {
            7: "Server executes tool and prepares result",
            6: "Tool result is serialized to JSON-RPC response format",
            5: "Server session manages response routing",
            4: f"Response transmitted via {'stdout pipe' if transport == 'stdio' else 'Server-Sent Event (SSE) stream'}",
            3: "IP packet routing back to client" if transport == "sse" else None,
            2: "Ethernet frame creation for return transmission" if transport == "sse" else None,
            1: f"{'Physical signals on CPU/memory bus' if transport == 'stdio' else 'Electrical/optical signals on network interface'}",
        }

        activity = activities.get(layer_num)
        if activity:
            print(f"← {activity}")
