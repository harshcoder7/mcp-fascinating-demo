"""Enhanced logging utility with colors and formatting."""
import sys
from datetime import datetime
from typing import Optional
from pathlib import Path

# Ensure colors is importable
if str(Path(__file__).parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).parent))

from colors import Colors, colorize, bold


class Logger:
    """Enhanced logger with color support and structured output."""

    def __init__(self, name: str = "MCP", log_file: Optional[str] = None):
        self.name = name
        self.log_file = log_file

    def _log(self, level: str, message: str, color: str):
        """Internal logging method."""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        prefix = f"[{timestamp}] [{self.name}] {level}:"
        colored_prefix = colorize(prefix, color)
        full_message = f"{colored_prefix} {message}"

        print(full_message, file=sys.stderr)

        # Also write to file if configured (without colors)
        if self.log_file:
            from .colors import strip_ansi
            with open(self.log_file, 'a', encoding='utf-8') as f:
                clean_message = strip_ansi(full_message)
                f.write(clean_message + '\n')

    def debug(self, message: str):
        """Log debug message (gray)."""
        self._log("DEBUG", message, Colors.DEBUG)

    def info(self, message: str):
        """Log info message (cyan)."""
        self._log("INFO ", message, Colors.INFO)

    def success(self, message: str):
        """Log success message (green)."""
        self._log("✓ OK ", message, Colors.SUCCESS)

    def warning(self, message: str):
        """Log warning message (yellow)."""
        self._log("⚠ WARN", message, Colors.WARNING)

    def error(self, message: str):
        """Log error message (red)."""
        self._log("✗ ERR", message, Colors.ERROR)

    def header(self, message: str):
        """Log header message (magenta, bold)."""
        separator = "=" * 60
        print(colorize(separator, Colors.HEADER), file=sys.stderr)
        print(bold(colorize(message, Colors.HEADER)), file=sys.stderr)
        print(colorize(separator, Colors.HEADER), file=sys.stderr)

    def section(self, message: str):
        """Log section message (cyan, bold)."""
        print("", file=sys.stderr)
        print(bold(colorize(f"▸ {message}", Colors.CYAN)), file=sys.stderr)
        print(colorize("-" * 60, Colors.CYAN), file=sys.stderr)

    def client_msg(self, message: str):
        """Log client message (blue)."""
        self._log("CLIENT", message, Colors.CLIENT)

    def server_msg(self, message: str):
        """Log server message (green)."""
        self._log("SERVER", message, Colors.SERVER)

    def transport_msg(self, message: str):
        """Log transport message (yellow)."""
        self._log("TRANS", message, Colors.TRANSPORT)
