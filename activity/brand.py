"""YoussTech Ember colours, fonts and the two helpers every generated asset uses."""
from pathlib import Path

from outline import Font, line

_FONTS = Path(__file__).parent / 'fonts'
bold, semi = Font(str(_FONTS / 'sg700.ttf')), Font(str(_FONTS / 'sg600.ttf'))
FG, MUTED, DIM, EMBER, AMBER, RED, BG = '#f4f2ee', '#8c8c91', '#5a5a60', '#ff4d1c', '#ff8a3d', '#ff2e3a', '#050505'
MONO = "'JetBrains Mono',ui-monospace,Consolas,monospace"


def path(font, text, x, y, size, fill):
    """Return (svg path, x position after the text)."""
    d, end = line(font, text, x, y, size)
    return f'<path fill="{fill}" d="{d}"/>', end


def save(name, svg):
    open(f'assets/{name}.svg', 'w', encoding='utf-8', newline='\n').write(svg)
