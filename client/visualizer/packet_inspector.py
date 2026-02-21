"""Packet inspector for visualizing JSON-RPC messages."""
import json
from datetime import datetime
from typing import Dict, Any
import sys
from pathlib import Path

# Ensure utils is importable
if str(Path(__file__).parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.colors import Colors, colorize


class PacketInspector:
    """Inspects and visualizes MCP JSON-RPC packets."""

    def __init__(self):
        self.packet_count = 0

    def inspect_request(self, packet: Dict[str, Any], transport: str = "unknown"):
        """Inspect and display a request packet."""
        self.packet_count += 1
        self._display_packet(packet, "REQUEST", Colors.CLIENT, transport)

    def inspect_response(self, packet: Dict[str, Any], transport: str = "unknown"):
        """Inspect and display a response packet."""
        self._display_packet(packet, "RESPONSE", Colors.SERVER, transport)

    def _display_packet(self, packet: Dict[str, Any], packet_type: str, color: str, transport: str):
        """Display a formatted packet with color."""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        json_str = json.dumps(packet, indent=2)
        size = len(json_str.encode())

        # Box drawing characters (ASCII-safe for Windows)
        horizontal = "="
        vertical = "|"

        # Create header
        title = f" MCP {packet_type} PACKET "
        width = 70

        print()
        print(colorize(horizontal * width, color))
        print(colorize(title.center(width), color))
        print(colorize(horizontal * width, color))
        print(colorize(f"{vertical} Transport: {transport.upper():<62}{vertical}", color))
        print(colorize(f"{vertical} Timestamp: {timestamp:<62}{vertical}", color))
        print(colorize(f"{vertical} Size: {size} bytes{' ' * (width - 17)}{vertical}", color))

        # Add method/tool info if present
        if "method" in packet:
            method = packet["method"]
            print(colorize(f"{vertical} Method: {method:<65}{vertical}", color))

        if "params" in packet and "name" in packet.get("params", {}):
            tool_name = packet["params"]["name"]
            print(colorize(f"{vertical} Tool: {tool_name:<67}{vertical}", color))

        print(colorize(horizontal * width, color))

        # Display JSON with syntax highlighting
        print(colorize("JSON Payload:", Colors.BOLD))
        print(self._highlight_json(json_str))

    def _highlight_json(self, json_str: str) -> str:
        """Apply syntax highlighting to JSON string."""
        lines = []
        for line in json_str.split('\n'):
            # Color keys (before colon)
            if '":' in line:
                parts = line.split('":', 1)
                key_part = parts[0]
                value_part = parts[1] if len(parts) > 1 else ""

                # Color the key
                colored_line = colorize(key_part, Colors.CYAN) + colorize('":', Colors.WHITE)

                # Color values based on type
                value_part = value_part.strip().rstrip(',')
                trailing_comma = ',' if value_part != value_part.rstrip(',') else ''

                if value_part.startswith('"') and value_part.endswith('"'):
                    # String value
                    colored_line += colorize(value_part, Colors.GREEN) + trailing_comma
                elif value_part in ['true', 'false']:
                    # Boolean
                    colored_line += colorize(value_part, Colors.MAGENTA) + trailing_comma
                elif value_part in ['null']:
                    # Null
                    colored_line += colorize(value_part, Colors.GRAY) + trailing_comma
                elif value_part and (value_part[0].isdigit() or value_part[0] == '-'):
                    # Number
                    colored_line += colorize(value_part, Colors.YELLOW) + trailing_comma
                else:
                    colored_line += value_part + trailing_comma

                lines.append(colored_line)
            else:
                # Brackets and structural elements
                lines.append(colorize(line, Colors.WHITE))

        return '\n'.join(lines)

    def display_hex_dump(self, data: str, max_bytes: int = 128):
        """Display hex dump of data."""
        print()
        print(colorize("Hex Dump:", Colors.BOLD))
        print(colorize("Offset  Hex                                             ASCII", Colors.GRAY))
        print(colorize("------  ------------------------------------------------ ----------------", Colors.GRAY))

        data_bytes = data.encode('utf-8')
        for i in range(0, min(len(data_bytes), max_bytes), 16):
            chunk = data_bytes[i:i+16]

            # Hex representation
            hex_str = ' '.join(f'{b:02x}' for b in chunk)
            hex_str = hex_str.ljust(48)

            # ASCII representation
            ascii_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)

            offset = f"0x{i:04x}"
            print(f"{colorize(offset, Colors.CYAN)}  {colorize(hex_str, Colors.YELLOW)} {colorize(ascii_str, Colors.GREEN)}")

        if len(data_bytes) > max_bytes:
            remaining = len(data_bytes) - max_bytes
            print(colorize(f"... ({remaining} more bytes)", Colors.GRAY))
        print()
