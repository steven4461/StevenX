# GAME library 1.0.0

The optional GAME library uses Pygame to open a window and draw simple 2D graphics.
Install its dependency from the StevenX_V4 folder:

```powershell
python -m pip install -r requirements-game.txt
```

Basic API:

- `GAME.NEW(width, height, title, background, fps)` creates a window.
- `window.RUNNING()` pumps window events and returns whether it remains open.
- `window.CLEAR(color)` clears the screen.
- `window.RECT(x, y, width, height, color, filled, line_width)` draws a rectangle.
- `window.CIRCLE(x, y, radius, color, filled, line_width)` draws a circle.
- `window.LINE(x1, y1, x2, y2, color, width)` draws a line.
- `window.TEXT(x, y, text, size, color)` draws text.
- `window.KEY_DOWN(key)` checks a key name such as `"space"` or `"left"`.
- `window.MOUSE_X()` / `window.MOUSE_Y()` return mouse coordinates.
- `window.MOUSE_DOWN(button)` checks mouse button 1, 2, or 3.
- `window.UPDATE()` presents the frame and caps the frame rate.
- `window.CLOSE()` closes the game window.

Colors accept common names, hex strings such as `"#4a90e2"`, or RGB lists such as `[74, 144, 226]`.
The window must call `UPDATE()` once per frame. Use `RUNNING()` in a `WHILE` loop so close events are processed.

Additional game methods:

- `window.LOAD_IMAGE(path)` loads an image file.
- `window.IMAGE(image, x, y, width, height)` draws an image, optionally scaled.
- `window.LOAD_SOUND(path)` loads a sound file (requires a working audio device).
- `window.PLAY_SOUND(sound, loops)` and `window.STOP_SOUND(sound)` control sound playback.
- `window.COLLIDE_RECT(x, y, width, height, other_x, other_y, other_width, other_height)` checks rectangle overlap.
- `window.DELTA_TIME()` returns the most recent frame duration in seconds.
