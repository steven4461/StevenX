from __future__ import annotations
import argparse
import sys
from pathlib import Path

from Engine.lexer import Lexer
from Engine.parser import Parser
from Engine.interpreter import Interpreter
from Engine.errors import StevenXError

VERSION = "0.1.0"

def execute(source: str, filename: str = "<input>", interpreter=None):
    lexer = Lexer(source, filename)
    tokens = lexer.tokenize()
    program = Parser(tokens, filename).parse()
    runner = interpreter or Interpreter()
    runner.run(program)
    return runner

def repl():
    print(f"Steven X Interpreter v{VERSION}")
    print("Interactive mode. Type EXIT to quit.")
    runner = Interpreter()
    while True:
        try:
            line = input("SX> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if line.strip().upper() in {"EXIT", "QUIT"}:
            break
        if not line.strip():
            continue
        try:
            execute(line, "<interactive>", runner)
        except StevenXError as exc:
            print(exc)
        except Exception as exc:
            print(f"Runtime error: {exc}")

def main():
    ap = argparse.ArgumentParser(description="Run Steven X source files.")
    ap.add_argument("file", nargs="?", help="A .sx source file")
    ap.add_argument("--version", action="version", version=f"Steven X {VERSION}")
    args = ap.parse_args()
    if not args.file:
        repl()
        return
    path = Path(args.file)
    try:
        source = path.read_text(encoding="utf-8")
        execute(source, str(path))
    except FileNotFoundError:
        print(f"File not found: {path}", file=sys.stderr)
        raise SystemExit(2)
    except StevenXError as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1)

if __name__ == "__main__":
    main()
