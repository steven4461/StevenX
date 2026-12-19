# Steven X IMAGE library

Version 1.0.0. A dependency-free vector drawing library for Steven X.
It creates SVG files, which can be opened in a web browser, Inkscape, or many image editors.

## Steven X usage

```text
IMPORT IMAGE
LET picture BE IMAGE.NEW(900, 1200, "white")
picture.RECT(40, 40, 820, 1120, "none", "#333333", 4, 18)
picture.CIRCLE(450, 350, 100, "#e9a15b", "#663311", 4)
picture.TEXT(450, 600, "Hello, Steven X!", 42, "#222222", "sans-serif", "middle", "bold")
LET output BE picture.SAVE_SVG("Output/hello.svg")
DISPLAY output
```

## Functions

- `IMAGE.NEW(width, height, background)` creates a canvas.
- `canvas.RECT(x, y, width, height, fill, stroke, stroke_width, radius)` draws a rectangle.
- `canvas.CIRCLE(x, y, radius, fill, stroke, stroke_width)` draws a circle.
- `canvas.LINE(x1, y1, x2, y2, color, width)` draws a line.
- `canvas.TEXT(x, y, text, size, color, font, anchor, weight)` draws text.
- `canvas.SAVE_SVG(filename)` saves an SVG file and returns its path.
- `canvas.SVG_TEXT()` returns the SVG source as text.

Colours may be CSS colour names or hex values such as `#fffaf1`.

## Output format

This first version exports SVG rather than PNG. SVG is a real image format and can be scaled without losing quality. Open the saved SVG in a browser and use the browser or an image editor to print or export it as PNG. Native PNG export can be added in a later version without changing the drawing commands.

## Installing

Keep the `Libraries/IMAGE` folder inside the main `StevenX` folder. The interpreter automatically discovers libraries in this folder when an `.sx` program runs `IMPORT IMAGE`.
