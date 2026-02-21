"""Flow diagram generator for visualizing request/response flow."""
import time
from typing import List, Tuple
import sys
from pathlib import Path

# Ensure utils is importable
if str(Path(__file__).parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.colors import Colors, colorize, bold


class FlowDiagram:
    """Generates ASCII flow diagrams for request/response visualization."""

    def __init__(self):
        self.timings: List[Tuple[str, float]] = []

    def start_timing(self):
        """Start timing measurement."""
        self.timings = []
        self.add_timing("Start")

    def add_timing(self, stage: str):
        """Add a timing point."""
        self.timings.append((stage, time.time()))

    def display_flow(self, transport: str = "unknown"):
        """Display request flow diagram."""
        print()
        print(bold(colorize(f"MCP Request Flow ({transport.upper()} Transport)", Colors.HEADER)))
        print()

        # Horizontal flow diagram
        if transport == "stdio":
            self._display_stdio_flow()
        elif transport == "sse":
            self._display_sse_flow()
        else:
            self._display_generic_flow()

        print()

    def _display_stdio_flow(self):
        """Display stdio-specific flow."""
        stages = [
            ("Client", Colors.CLIENT),
            ("JSON-RPC", Colors.CYAN),
            ("Stdin Pipe", Colors.YELLOW),
            ("Server", Colors.SERVER),
            ("Tool", Colors.GREEN),
        ]

        # Forward flow
        print(colorize("REQUEST:", Colors.BOLD))
        arrow = colorize("-[CALL]->", Colors.YELLOW)
        parts = [colorize(name, color) for name, color in stages]
        print(f"  {arrow.join(parts)}")

        # Return flow
        print()
        print(colorize("RESPONSE:", Colors.BOLD))
        reverse_stages = list(reversed(stages))
        arrow = colorize("<-[RESULT]-", Colors.GREEN)
        parts = [colorize(name, color) for name, color in reverse_stages]
        print(f"  {arrow.join(parts)}")

    def _display_sse_flow(self):
        """Display SSE-specific flow."""
        stages = [
            ("Client", Colors.CLIENT),
            ("HTTP POST", Colors.YELLOW),
            ("Network", Colors.CYAN),
            ("Server", Colors.SERVER),
            ("Tool", Colors.GREEN),
        ]

        # Forward flow
        print(colorize("REQUEST:", Colors.BOLD))
        arrow = colorize("-[POST]->", Colors.YELLOW)
        parts = [colorize(name, color) for name, color in stages]
        print(f"  {arrow.join(parts)}")

        # Return flow
        print()
        print(colorize("RESPONSE:", Colors.BOLD))
        response_stages = [
            ("Tool", Colors.GREEN),
            ("Server", Colors.SERVER),
            ("SSE Stream", Colors.YELLOW),
            ("Network", Colors.CYAN),
            ("Client", Colors.CLIENT),
        ]
        arrow = colorize("-[SSE]->", Colors.GREEN)
        parts = [colorize(name, color) for name, color in response_stages]
        print(f"  {arrow.join(parts)}")

    def _display_generic_flow(self):
        """Display generic flow diagram."""
        print("  Client -> Transport -> Server -> Tool")
        print("    ^                                  |")
        print("    +----------[RESULT]----------------+")

    def display_waterfall(self):
        """Display timing waterfall chart."""
        if len(self.timings) < 2:
            return

        print()
        print(bold(colorize("Timing Waterfall", Colors.HEADER)))
        print()

        start_time = self.timings[0][1]
        max_time = self.timings[-1][1] - start_time
        bar_width = 40

        for i, (stage, timestamp) in enumerate(self.timings):
            elapsed_ms = (timestamp - start_time) * 1000

            # Calculate bar position and length
            if i == 0:
                bar_pos = 0
                bar_len = 1
            else:
                prev_time = (self.timings[i-1][1] - start_time) * 1000
                bar_pos = int((prev_time / (max_time * 1000)) * bar_width) if max_time > 0 else 0
                bar_len = max(1, int(((elapsed_ms - prev_time) / (max_time * 1000)) * bar_width)) if max_time > 0 else 1

            # Build the bar (ASCII-safe)
            bar = '.' * bar_pos + '#' * bar_len + '.' * (bar_width - bar_pos - bar_len)

            # Format stage name and timing
            stage_name = stage.ljust(20)
            timing = f"({elapsed_ms:>6.1f}ms)"

            print(f"  {colorize(stage_name, Colors.CYAN)} {colorize(bar, Colors.GREEN)} {colorize(timing, Colors.YELLOW)}")

        # Total time
        total_ms = (self.timings[-1][1] - start_time) * 1000
        print()
        print(f"  {colorize('Total:', Colors.BOLD)} {colorize(f'{total_ms:.1f}ms', Colors.BRIGHT_GREEN)}")
        print()

    def display_progress_bar(self, current: int, total: int, message: str = ""):
        """Display a progress bar."""
        if total == 0:
            return

        percent = int((current / total) * 100)
        filled = int((current / total) * 30)
        bar = '=' * filled + '-' * (30 - filled)

        print(f"\r  [{colorize(bar, Colors.GREEN)}] {percent}% {message}", end='', flush=True)

        if current >= total:
            print()  # New line when complete
