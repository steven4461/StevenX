"""Simple SVG image creation backend for Steven X. Uses only Python's standard library."""
from html import escape
from pathlib import Path

class Canvas:
    def __init__(self, width, height, background="white"):
        self.width = int(width)
        self.height = int(height)
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Canvas dimensions must be positive")
        self.parts = [f'<rect x="0" y="0" width="{self.width}" height="{self.height}" fill="{_color(background)}"/>']

    def RECT(self, x, y, width, height, fill="none", stroke="none", stroke_width=1, radius=0):
        self.parts.append(f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(width)}" height="{_n(height)}" rx="{_n(radius)}" fill="{_color(fill)}" stroke="{_color(stroke)}" stroke-width="{_n(stroke_width)}"/>')
        return self

    def CIRCLE(self, x, y, radius, fill="none", stroke="none", stroke_width=1):
        self.parts.append(f'<circle cx="{_n(x)}" cy="{_n(y)}" r="{_n(radius)}" fill="{_color(fill)}" stroke="{_color(stroke)}" stroke-width="{_n(stroke_width)}"/>')
        return self

    def LINE(self, x1, y1, x2, y2, color="black", width=2):
        self.parts.append(f'<line x1="{_n(x1)}" y1="{_n(y1)}" x2="{_n(x2)}" y2="{_n(y2)}" stroke="{_color(color)}" stroke-width="{_n(width)}" stroke-linecap="round"/>')
        return self

    def TEXT(self, x, y, content, size=24, color="black", font="sans-serif", anchor="start", weight="normal"):
        self.parts.append(f'<text x="{_n(x)}" y="{_n(y)}" font-family="{escape(str(font), quote=True)}" font-size="{_n(size)}" fill="{_color(color)}" text-anchor="{escape(str(anchor), quote=True)}" font-weight="{escape(str(weight), quote=True)}">{escape(str(content))}</text>')
        return self

    def SAVE_SVG(self, filename):
        target = Path(str(filename))
        target.parent.mkdir(parents=True, exist_ok=True)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}">'
               + ''.join(self.parts) + '</svg>')
        target.write_text(svg, encoding="utf-8")
        return str(target)

    def SVG_TEXT(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}">'
                + ''.join(self.parts) + '</svg>')

def _n(value):
    number = float(value)
    return str(int(number)) if number.is_integer() else str(number)

def _color(value):
    value = str(value)
    # Accept common named colours and hex colours; reject markup injection.
    if not value or any(ch in value for ch in '<>"\''):
        raise ValueError("Invalid colour value")
    return value

def new(width, height, background="white"):
    return Canvas(width, height, background)

EXPORTS = {
    "NEW": new,
    "VERSION": "1.0.0",
}
