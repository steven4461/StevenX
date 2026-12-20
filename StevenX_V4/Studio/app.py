from __future__ import annotations

import os
import queue
import re
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

ROOT = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent.parent
KEYWORDS = {
    "PROGRAM", "END", "LET", "BE", "SET", "TO", "DISPLAY", "ASK", "AND",
    "STORE", "IN", "IF", "THEN", "ELSE", "REPEAT", "TIMES", "WHILE", "DO",
    "FUNCTION", "WITH", "CALL", "RETURN", "IMPORT", "STOP", "IS", "GREATER",
    "LESS", "THAN", "NOT", "OR", "TRUE", "FALSE", "NULL",
}

class Studio:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Steven X Studio 4.0.0")
        self.root.geometry("1360x860")
        self.root.minsize(980, 640)
        self.current_file: Path | None = None
        self.process: subprocess.Popen | None = None
        self.output_queue: queue.Queue[str] = queue.Queue()
        self._build_menu()
        self._build_toolbar()
        self._build_layout()
        self._bind_shortcuts()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.new_file()
        self.root.after(80, self._poll_output)

    def _build_menu(self):
        bar = tk.Menu(self.root)
        file_menu = tk.Menu(bar, tearoff=False)
        file_menu.add_command(label="New", accelerator="Ctrl+N", command=self.new_file)
        file_menu.add_command(label="Open...", accelerator="Ctrl+O", command=self.open_file)
        file_menu.add_command(label="Save", accelerator="Ctrl+S", command=self.save_file)
        file_menu.add_command(label="Save As...", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label="Open Project Folder...", command=self.open_folder)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.destroy)
        bar.add_cascade(label="File", menu=file_menu)
        run_menu = tk.Menu(bar, tearoff=False)
        run_menu.add_command(label="Run", accelerator="F5", command=self.run_file)
        run_menu.add_command(label="Stop", accelerator="Shift+F5", command=self.stop_file)
        bar.add_cascade(label="Run", menu=run_menu)
        help_menu = tk.Menu(bar, tearoff=False)
        help_menu.add_command(label="About Steven X Studio", command=lambda: messagebox.showinfo(
            "About", "Steven X Studio 4.0\nA lightweight editor for the Steven X language.\nBuilt with Python's standard library."))
        bar.add_cascade(label="Help", menu=help_menu)
        self.root.config(menu=bar)

    def _build_toolbar(self):
        frame = ttk.Frame(self.root, padding=(6, 5))
        frame.pack(fill="x")
        for label, command in [("New", self.new_file), ("Open", self.open_file),
                               ("Save", self.save_file), ("▶ Run (F5)", self.run_file),
                               ("■ Stop", self.stop_file)]:
            ttk.Button(frame, text=label, command=command).pack(side="left", padx=3)
        self.status = tk.StringVar(value="Ready")
        ttk.Label(frame, textvariable=self.status).pack(side="right", padx=8)

    def _build_layout(self):
        outer = ttk.Panedwindow(self.root, orient="vertical")
        outer.pack(fill="both", expand=True)
        upper = ttk.Panedwindow(outer, orient="horizontal")
        outer.add(upper, weight=4)
        left = ttk.Frame(upper, width=230)
        upper.add(left, weight=1)
        ttk.Label(left, text="PROJECT FILES", padding=6).pack(anchor="w")
        self.tree = ttk.Treeview(left, show="tree")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", self._tree_open)
        right = ttk.Frame(upper)
        upper.add(right, weight=5)
        self.file_label = tk.StringVar(value="Untitled.sx")
        ttk.Label(right, textvariable=self.file_label, padding=5).pack(anchor="w")
        editor_frame = ttk.Frame(right)
        editor_frame.pack(fill="both", expand=True)
        self.line_numbers = tk.Text(editor_frame, width=5, padx=5, takefocus=0,
                                    borderwidth=0, background="#20242b", foreground="#89919d",
                                    state="disabled", font=("Consolas", 11), wrap="none")
        self.line_numbers.pack(side="left", fill="y")
        self.editor = tk.Text(editor_frame, undo=True, wrap="none", font=("Consolas", 11),
                              background="#171a21", foreground="#e6e6e6", insertbackground="white",
                              selectbackground="#394b68", padx=8, pady=8, tabs=(36,))
        ybar = ttk.Scrollbar(editor_frame, orient="vertical", command=self._scroll_both)
        self.ybar = ybar
        xbar = ttk.Scrollbar(right, orient="horizontal", command=self.editor.xview)
        self.editor.configure(yscrollcommand=self._editor_yview, xscrollcommand=xbar.set)
        self.editor.pack(side="left", fill="both", expand=True)
        ybar.pack(side="right", fill="y")
        xbar.pack(fill="x")
        self.editor.tag_configure("keyword", foreground="#c792ea")
        self.editor.tag_configure("string", foreground="#c3e88d")
        self.editor.tag_configure("number", foreground="#f78c6c")
        self.editor.tag_configure("comment", foreground="#78818f")
        self.editor.tag_configure("builtin", foreground="#82aaff")
        self.editor.bind("<KeyRelease>", self._on_edit)
        self.editor.bind("<MouseWheel>", self._mousewheel)
        self.editor.bind("<Tab>", self._indent)
        bottom = ttk.Frame(outer)
        outer.add(bottom, weight=1)
        ttk.Label(bottom, text="OUTPUT / DEBUG CONSOLE", padding=5).pack(anchor="w")
        self.console = tk.Text(bottom, height=10, state="disabled", wrap="word",
                               background="#101318", foreground="#d6deeb",
                               insertbackground="white", font=("Consolas", 10))
        self.console.pack(fill="both", expand=True, padx=4, pady=(0, 2))
        input_row = ttk.Frame(bottom, padding=(4, 0, 4, 4))
        input_row.pack(fill="x")
        ttk.Label(input_row, text="Input:").pack(side="left", padx=(0, 6))
        self.input_entry = ttk.Entry(input_row)
        self.input_entry.pack(side="left", fill="x", expand=True)
        self.input_entry.bind("<Return>", self._send_input)
        self.console.tag_configure("error", foreground="#ff6b6b")
        self.console.tag_configure("system", foreground="#82aaff")

    def _bind_shortcuts(self):
        self.root.bind_all("<Control-n>", lambda e: self.new_file())
        self.root.bind_all("<Control-o>", lambda e: self.open_file())
        self.root.bind_all("<Control-s>", lambda e: self.save_file())
        self.root.bind_all("<F5>", lambda e: self.run_file())
        self.root.bind_all("<Shift-F5>", lambda e: self.stop_file())

    def _append_console(self, text: str, tag: str | None = None):
        self.console.configure(state="normal")
        self.console.insert("end", text, tag or ())
        self.console.see("end")
        self.console.configure(state="disabled")

    def _clear_console(self):
        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.configure(state="disabled")

    def new_file(self):
        if not self._confirm_discard():
            return
        self.current_file = None
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", "PROGRAM MyProgram\n\nDISPLAY \"Hello from Steven X!\"\n\nEND PROGRAM\n")
        self.file_label.set("Untitled.sx")
        self.editor.edit_modified(False)
        self._refresh_numbers(); self._highlight()
        self.status.set("New file")

    def _on_close(self):
        if self._confirm_discard():
            self.stop_file()
            self.root.destroy()

    def _confirm_discard(self) -> bool:
        if not self.editor.edit_modified():
            return True
        answer = messagebox.askyesnocancel("Unsaved changes", "Save changes before continuing?")
        if answer is None: return False
        if answer: return self.save_file()
        return True

    def open_file(self):
        if not self._confirm_discard(): return
        path = filedialog.askopenfilename(title="Open Steven X file",
            filetypes=[("Steven X files", "*.sx"), ("Text files", "*.txt"), ("All files", "*.*")])
        if path: self._load_file(Path(path))

    def _load_file(self, path: Path):
        try: content = path.read_text(encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("Open failed", str(exc)); return
        self.current_file = path
        self.editor.delete("1.0", "end"); self.editor.insert("1.0", content)
        self.file_label.set(str(path)); self.editor.edit_modified(False)
        self._refresh_numbers(); self._highlight(); self.status.set("Opened")

    def save_file(self) -> bool:
        if self.current_file is None: return self.save_as()
        try:
            self.current_file.write_text(self.editor.get("1.0", "end-1c"), encoding="utf-8")
            self.editor.edit_modified(False); self.status.set("Saved")
            return True
        except OSError as exc:
            messagebox.showerror("Save failed", str(exc)); return False

    def save_as(self) -> bool:
        path = filedialog.asksaveasfilename(title="Save Steven X file", defaultextension=".sx",
            filetypes=[("Steven X files", "*.sx"), ("All files", "*.*")])
        if not path: return False
        self.current_file = Path(path); self.file_label.set(str(self.current_file))
        return self.save_file()

    def open_folder(self):
        folder = filedialog.askdirectory(title="Choose Steven X project folder")
        if not folder: return
        self._populate_tree(Path(folder))

    def _populate_tree(self, folder: Path):
        self.tree.delete(*self.tree.get_children())
        root_id = self.tree.insert("", "end", text=folder.name or str(folder), open=True, values=(str(folder),))
        self._add_tree_children(root_id, folder)
        self.status.set(f"Project: {folder}")

    def _add_tree_children(self, parent, folder: Path):
        try: children = sorted(folder.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        except OSError: return
        for path in children:
            if path.name.startswith(".") or path.name == "__pycache__": continue
            if path.is_dir():
                node = self.tree.insert(parent, "end", text=path.name, open=False, values=(str(path),))
                self._add_tree_children(node, path)
            elif path.suffix.lower() in {".sx", ".md", ".json", ".py"}:
                self.tree.insert(parent, "end", text=path.name, values=(str(path),))

    def _tree_open(self, _event=None):
        item = self.tree.focus(); values = self.tree.item(item, "values")
        if not values: return
        path = Path(values[0])
        if path.is_file() and path.suffix.lower() in {".sx", ".txt", ".md", ".json", ".py"}:
            if self._confirm_discard(): self._load_file(path)

    def run_file(self):
        if self.process and self.process.poll() is None:
            messagebox.showinfo("Already running", "Stop the current program before starting another.")
            return
        if not self.save_file(): return
        if self.current_file is None: return
        self._clear_console()
        self._append_console(f"Running {self.current_file.name}...\n", "system")
        command = ([str(ROOT / "StevenXRunner.exe"), str(self.current_file)]
                   if getattr(sys, "frozen", False) else
                   [sys.executable, str(ROOT / "main.py"), str(self.current_file)])
        try:
            self.process = subprocess.Popen(command, cwd=str(self.current_file.parent), stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, stdin=subprocess.PIPE, text=True,
                encoding="utf-8", errors="replace", bufsize=1)
        except OSError as exc:
            self._append_console(f"Could not start interpreter: {exc}\n", "error"); return
        self.status.set("Running")
        threading.Thread(target=self._read_process, args=(self.process,), daemon=True).start()

    def _send_input(self, _event=None):
        value = self.input_entry.get()
        self.input_entry.delete(0, "end")
        process = self.process
        if process and process.poll() is None and process.stdin:
            try:
                process.stdin.write(value + "\n")
                process.stdin.flush()
            except (OSError, BrokenPipeError):
                self._append_console("[Program is no longer accepting input.]\n", "system")
        return "break"

    def _read_process(self, process):
        try:
            for line in process.stdout:
                self.output_queue.put(line)
            code = process.wait()
            self.output_queue.put(f"\n[Program exited with code {code}]\n")
        except Exception as exc:
            self.output_queue.put(f"\n[Runner error: {exc}]\n")

    def _poll_output(self):
        try:
            while True:
                line = self.output_queue.get_nowait()
                tag = "error" if ("Error" in line or "error" in line or "Traceback" in line) else None
                self._append_console(line, tag)
                if "[Program exited" in line or "[Runner error" in line:
                    self.status.set("Ready")
        except queue.Empty:
            pass
        self.root.after(80, self._poll_output)

    def stop_file(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            self._append_console("\n[Stop requested]\n", "system")
            self.status.set("Stopping")

    def _on_edit(self, _event=None):
        self._refresh_numbers(); self._highlight(); self.status.set("Modified" if self.editor.edit_modified() else "Ready")

    def _refresh_numbers(self):
        count = int(self.editor.index("end-1c").split(".")[0])
        nums = "\n".join(str(i) for i in range(1, count + 1))
        self.line_numbers.configure(state="normal")
        self.line_numbers.delete("1.0", "end"); self.line_numbers.insert("1.0", nums)
        self.line_numbers.configure(state="disabled")

    def _highlight(self):
        text = self.editor.get("1.0", "end-1c")
        for tag in ("keyword", "string", "number", "comment", "builtin"):
            self.editor.tag_remove(tag, "1.0", "end")
        patterns = [("comment", r"\#[^\n]*"), ("string", r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''),
                    ("number", r"\b\d+(?:\.\d+)?\b"),
                    ("builtin", r"\b(?:LENGTH|TO_TEXT|TO_NUMBER|TO_DECIMAL|ABS|ROUND|MIN|MAX|TYPE_OF)\b")]
        for tag, pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                self.editor.tag_add(tag, f"1.0+{match.start()}c", f"1.0+{match.end()}c")
        for match in re.finditer(r"\b[A-Za-z_][A-Za-z_0-9]*\b", text):
            if match.group().upper() in KEYWORDS:
                self.editor.tag_add("keyword", f"1.0+{match.start()}c", f"1.0+{match.end()}c")

    def _editor_yview(self, first, last):
        self.line_numbers.yview_moveto(first)
        if hasattr(self, "ybar"):
            self.ybar.set(first, last)

    def _scroll_both(self, *args):
        self.editor.yview(*args); self.line_numbers.yview(*args)

    def _mousewheel(self, event):
        self.line_numbers.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _indent(self, event):
        self.editor.insert("insert", "    ")
        return "break"


def main():
    root = tk.Tk()
    try:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#202631")
        style.configure("TLabel", background="#202631", foreground="#e6edf7", font=("Segoe UI", 9))
        style.configure("TButton", padding=(10, 6), font=("Segoe UI", 9, "bold"), background="#303b4d", foreground="#edf3ff")
        style.map("TButton", background=[("active", "#40516a")])
        style.configure("TPanedwindow", background="#202631")
    except tk.TclError:
        pass
    Studio(root)
    root.mainloop()

if __name__ == "__main__":
    main()
