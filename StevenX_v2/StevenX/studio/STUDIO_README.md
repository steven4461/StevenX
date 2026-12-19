# Steven X Studio 0.1

A lightweight graphical editor for Steven X, built using Python's standard library (Tkinter).

## Run it

1. Install Python 3.10 or newer on Windows. The standard Windows Python installer normally includes Tcl/Tk.
2. Extract the complete Steven X folder.
3. Open PowerShell in the folder containing `studio.py` and `main.py`.
4. Run:

```powershell
py studio.py
```

If `py` is unavailable, use `python studio.py`.

## Included features

- New, open, save, and Save As for `.sx` files
- Project folder browser (double-click a file to open it)
- Syntax highlighting for Steven X keywords, strings, numbers, comments, and built-ins
- Line numbers and automatic four-space indentation
- Run the current file with F5
- Stop a running program
- Output and basic error console
- No third-party Python packages required

## Build Windows executables

Install PyInstaller once:

```powershell
py -m pip install pyinstaller
```

Build the interpreter runner first (console application):

```powershell
py -m PyInstaller --noconfirm --clean --onefile --console --name StevenXRunner main.py
```

Then build Studio (GUI application):

```powershell
py -m PyInstaller --noconfirm --clean --onedir --windowed --name StevenXStudio studio.py
```

Copy `dist\StevenXRunner.exe` into `dist\StevenXStudio\` so both executables sit in the same folder. Distribute the complete `dist\StevenXStudio` folder. Studio detects when it is packaged and launches `StevenXRunner.exe` to run `.sx` programs. This two-executable arrangement keeps the editor and interpreter separate and avoids requiring users to install Python.

## Current limitations

This is Studio 0.1, an editor and runner, not yet a full source-level debugger. It does not currently support breakpoints, stepping, pausing, or live variable inspection. Those require execution hooks in the interpreter. Programs using `ASK` cannot receive interactive input through the current output panel; input redirection is a planned improvement. The Stop button terminates the interpreter process.
