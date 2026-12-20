# Steven X 4.0.0

Steven X is a small interpreted programming language for Windows and other Python-supported desktops. This release combines the V3 interpreter architecture with the supplied Studio editor and external IMAGE/GAME libraries.

## Requirements

- Python 3.10 or newer.
- Tk support in the Python installation (included with the standard Windows installer).
- Pygame is optional and only needed for `IMPORT GAME`.

## Start Studio on Windows

1. Extract this ZIP to a normal writable folder.
2. Double-click **Start Studio.bat**.
3. Open `Programs/HelloWorld.sx` and press **F5**.

If the `py` launcher is unavailable, the launcher tries `python`. You can also start Studio with `python launch_studio.py`.

## Run from a terminal

```powershell
py -3 main.py Programs/HelloWorld.sx
py -3 main.py Programs/ImageDemo.sx
py -3 main.py Programs/GameDemo.sx
py -3 main.py --version
```

## Optional game support

```powershell
py -3 -m pip install -r requirements-game.txt
```

Then open `Programs/GameDemo.sx` in Studio and press F5. The IMAGE library uses Python's standard library and requires no install.

## Project structure

- `Engine/`: lexer, parser, interpreter, runtime, and guarded file-write support.
- `Studio/`: Tkinter desktop editor.
- `Libraries/IMAGE/`: dependency-free SVG drawing.
- `Libraries/GAME/`: optional Pygame 2D drawing, input, sprites, audio, and collision helpers.
- `Programs/`: runnable `.sx` examples.
- `Output/`: generated files.
- `tests/`: automated interpreter and library tests.

## Language capabilities

`LET`, `SET`, `DISPLAY`, `ASK`, `IF/ELSE`, `REPEAT`, `WHILE`, `FUNCTION`, `CALL`, `RETURN`, `IMPORT`, lists, arithmetic, comparisons, boolean operators, member access, indexing, and function calls.

## Verify the build

```powershell
py -3 -m unittest discover -s tests -v
```

## Safety and compatibility notes

Steven X executes programs with the permissions of the account running it. Only run `.sx` programs and external libraries you trust. External Python libraries are executable code, not sandboxed plugins. `FILES.WRITE` is intended for project files and uses the V3 guard for protected system-path reload detection; it is not an operating-system security boundary.

The interpreter is a tree-walking interpreter: it parses Steven X into an internal syntax tree and evaluates that tree by calling Python runtime functions. It does not transpile source files into Python source code.
