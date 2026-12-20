from __future__ import annotations
import argparse, sys
from pathlib import Path
from Engine.lexer import Lexer
from Engine.parser import Parser
from Engine.interpreter import Interpreter
from Engine.errors import StevenXError
from Engine.guard import PlaygroundGuard, SystemReloadSignal
VERSION="4.0.0"

def boot():
    guard=PlaygroundGuard(Path(__file__).resolve().parent)
    guard.set_stage("CORE"); runner=Interpreter(guard=guard)
    guard.set_stage("LIBRARIES"); guard.set_stage("INTERFACE")
    return runner

def execute(source: str, filename="<input>", interpreter=None):
    program=Parser(Lexer(source,filename).tokenize(),filename).parse()
    runner=interpreter or boot(); runner.run(program); return runner

def repl():
    print(f"Steven X Interpreter v{VERSION}\nInteractive mode. Type EXIT to quit.")
    runner=boot()
    while True:
        try: line=input("SX> ")
        except (EOFError,KeyboardInterrupt): print(); break
        if line.strip().upper() in {"EXIT","QUIT"}: break
        if not line.strip(): continue
        try: execute(line,"<interactive>",runner)
        except SystemReloadSignal as exc: print(f"[Reloading] {exc}"); runner=boot()
        except StevenXError as exc: print(exc)
        except Exception as exc: print(f"Runtime error: {exc}")

def main():
    ap=argparse.ArgumentParser(description="Run Steven X source files.")
    ap.add_argument("file",nargs="?",help="A .sx source file"); ap.add_argument("--version",action="version",version=f"Steven X {VERSION}")
    args=ap.parse_args()
    if not args.file: repl(); return
    path=Path(args.file)
    try: execute(path.read_text(encoding="utf-8"),str(path))
    except FileNotFoundError: print(f"File not found: {path}",file=sys.stderr); raise SystemExit(2)
    except SystemReloadSignal as exc:
        print(f"[Reloading] {exc}",file=sys.stderr); execute(path.read_text(encoding="utf-8"),str(path),boot())
    except StevenXError as exc: print(exc,file=sys.stderr); raise SystemExit(1)

if __name__=="__main__": main()
