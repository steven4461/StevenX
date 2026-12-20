# Steven X Studio 4.0.0

Studio is a Tkinter editor for `.sx` programs. It includes file open/save, a project tree, line numbers, syntax highlighting, a run/stop toolbar, keyboard shortcuts, and an output console.

## Controls

- `Ctrl+N`: new file
- `Ctrl+O`: open file
- `Ctrl+S`: save
- `F5`: run the current file
- `Shift+F5`: request program stop
- `Tab`: insert four spaces

Use **File → Open Project Folder** to populate the project tree. Double-click a file to open it. The output console shows program output and process exit status.

Studio launches the interpreter as a separate process so long-running programs can be stopped without freezing the editor.
