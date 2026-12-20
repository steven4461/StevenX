# Steven X V4.0.0: technical guide

## Architecture

Source code is tokenized by `Engine/lexer.py`, parsed into an internal syntax tree by `Engine/parser.py`, and evaluated by `Engine/interpreter.py`. `Engine/runtime.py` provides nested variable environments. `Engine/guard.py` manages controlled file writes and system reload signals.

The interpreter is not a Python transpiler. Python is the host runtime, and the interpreter evaluates Steven X operations directly. External libraries are Python packages located at `Libraries/<NAME>/` and expose a dictionary named `EXPORTS` from `__init__.py`.

## Basic language examples

```text
PROGRAM Hello
LET name BE "Steven X"
DISPLAY "Hello, " + name
END PROGRAM
```

```text
LET total BE 0
REPEAT 5 TIMES
    SET total TO total + 2
END REPEAT
DISPLAY total
```

```text
FUNCTION ADD WITH a, b
    RETURN a + b
END FUNCTION
DISPLAY ADD(8, 9)
```

## Built-ins

`LENGTH`, `TO_TEXT`, `TO_NUMBER`, `TO_DECIMAL`, `ABS`, `ROUND`, `MIN`, `MAX`, and `TYPE_OF`. Constants: `TRUE`, `FALSE`, and `NULL`.

## Built-in modules

- `MATH`: `SQUARE_ROOT`, `sqrt`, `floor`, `ceil`, `sin`, `cos`, `tan`, `pi`, `e`, `pow`, `factorial`.
- `RANDOM`: `NUMBER(low, high)`, `CHOICE(list)`, `SEED(value)`.
- `TIME`: `SLEEP(seconds)`, `NOW()`.
- `TEXT`: `UPPER`, `LOWER`, `TRIM`, `REPLACE`.
- `JSON`: `PARSE(text)`, `STRINGIFY(value)`.
- `FILES`: `READ(path)`, `WRITE(path, content)`, `EXISTS(path)`.

## IMAGE library

`IMPORT IMAGE` then `LET canvas BE IMAGE.NEW(width, height, background)`. Methods: `RECT`, `CIRCLE`, `LINE`, `TEXT`, `SAVE_SVG`, and `SVG_TEXT`. Files are SVG, not raster PNG.

## GAME library

`IMPORT GAME` then create a window with `GAME.NEW(width, height, title, background, fps)`. Window methods: `RUNNING`, `CLEAR`, `RECT`, `CIRCLE`, `LINE`, `TEXT`, `KEY_DOWN`, `MOUSE_X`, `MOUSE_Y`, `MOUSE_DOWN`, `LOAD_IMAGE`, `IMAGE`, `LOAD_SOUND`, `PLAY_SOUND`, `STOP_SOUND`, `COLLIDE_RECT`, `DELTA_TIME`, `UPDATE`, `CLOSE`. Install optional dependency with `py -3 -m pip install -r requirements-game.txt`.

## Testing

Run `py -3 -m unittest discover -s tests -v`. Pygame window tests are intentionally not launched in automated headless tests.

## Security

Programs and libraries execute as the current user. The guard is an integrity feature, not a sandbox. Do not run untrusted `.sx` files or Python library packages.
