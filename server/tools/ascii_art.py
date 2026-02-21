"""ASCII art generator tool for MCP demo."""
from typing import Dict

try:
    import pyfiglet
    PYFIGLET_AVAILABLE = True
except ImportError:
    PYFIGLET_AVAILABLE = False


# Fallback simple ASCII art if pyfiglet not available
SIMPLE_LETTERS = {
    'A': ['  A  ', ' A A ', 'AAAAA', 'A   A', 'A   A'],
    'B': ['BBBB ', 'B   B', 'BBBB ', 'B   B', 'BBBB '],
    'C': [' CCC ', 'C   C', 'C    ', 'C   C', ' CCC '],
    'D': ['DDDD ', 'D   D', 'D   D', 'D   D', 'DDDD '],
    'E': ['EEEEE', 'E    ', 'EEEE ', 'E    ', 'EEEEE'],
    'F': ['FFFFF', 'F    ', 'FFFF ', 'F    ', 'F    '],
    'G': [' GGG ', 'G    ', 'G  GG', 'G   G', ' GGG '],
    'H': ['H   H', 'H   H', 'HHHHH', 'H   H', 'H   H'],
    'I': ['IIIII', '  I  ', '  I  ', '  I  ', 'IIIII'],
    'J': ['JJJJJ', '    J', '    J', 'J   J', ' JJJ '],
    'K': ['K   K', 'K  K ', 'KKK  ', 'K  K ', 'K   K'],
    'L': ['L    ', 'L    ', 'L    ', 'L    ', 'LLLLL'],
    'M': ['M   M', 'MM MM', 'M M M', 'M   M', 'M   M'],
    'N': ['N   N', 'NN  N', 'N N N', 'N  NN', 'N   N'],
    'O': [' OOO ', 'O   O', 'O   O', 'O   O', ' OOO '],
    'P': ['PPPP ', 'P   P', 'PPPP ', 'P    ', 'P    '],
    'Q': [' QQQ ', 'Q   Q', 'Q   Q', 'Q  Q ', ' QQ Q'],
    'R': ['RRRR ', 'R   R', 'RRRR ', 'R  R ', 'R   R'],
    'S': [' SSS ', 'S    ', ' SSS ', '    S', 'SSSS '],
    'T': ['TTTTT', '  T  ', '  T  ', '  T  ', '  T  '],
    'U': ['U   U', 'U   U', 'U   U', 'U   U', ' UUU '],
    'V': ['V   V', 'V   V', 'V   V', ' V V ', '  V  '],
    'W': ['W   W', 'W   W', 'W W W', 'WW WW', 'W   W'],
    'X': ['X   X', ' X X ', '  X  ', ' X X ', 'X   X'],
    'Y': ['Y   Y', ' Y Y ', '  Y  ', '  Y  ', '  Y  '],
    'Z': ['ZZZZZ', '   Z ', '  Z  ', ' Z   ', 'ZZZZZ'],
    ' ': ['     ', '     ', '     ', '     ', '     '],
}


def generate_ascii_art(text: str, style: str = "standard") -> Dict:
    """
    Generate ASCII art from text.

    Args:
        text: Text to convert to ASCII art
        style: Font style (e.g., "standard", "banner", "big", "block", "simple")

    Returns:
        Dictionary with ASCII art and metadata
    """
    text = text.upper()[:20]  # Limit length for display

    if PYFIGLET_AVAILABLE and style != "simple":
        try:
            # Try to use pyfiglet with requested style
            figlet = pyfiglet.Figlet(font=style)
            art = figlet.renderText(text)
            method = f"pyfiglet with '{style}' font"
        except pyfiglet.FontNotFound:
            # Fall back to standard if font not found
            try:
                figlet = pyfiglet.Figlet(font="standard")
                art = figlet.renderText(text)
                method = "pyfiglet with 'standard' font (fallback)"
            except:
                art = _simple_ascii_art(text)
                method = "simple built-in ASCII art (pyfiglet error)"
    else:
        art = _simple_ascii_art(text)
        method = "simple built-in ASCII art"

    return {
        "original_text": text,
        "ascii_art": art,
        "style": style,
        "method": method,
        "width": max(len(line) for line in art.split('\n')) if art else 0,
        "height": len(art.split('\n')),
        "size_bytes": len(art.encode()),
    }


def _simple_ascii_art(text: str) -> str:
    """Generate simple ASCII art using built-in font."""
    lines = ['', '', '', '', '']

    for char in text:
        if char in SIMPLE_LETTERS:
            letter_lines = SIMPLE_LETTERS[char]
            for i in range(5):
                lines[i] += letter_lines[i] + ' '
        else:
            # Unknown character - use space
            for i in range(5):
                lines[i] += '      '

    return '\n'.join(lines)
