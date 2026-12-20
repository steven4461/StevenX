import math
import random
import time
import json
import importlib.util
import sys
from pathlib import Path
from .runtime import Environment
from .errors import RuntimeErrorSX
from .guard import PlaygroundGuard, SystemReloadSignal

class ReturnSignal(Exception):
    def __init__(self, value): self.value = value
class StopSignal(Exception): pass

class Function:
    def __init__(self, name, params, body):
        self.name, self.params, self.body = name, params, body

class Module:
    def __init__(self, name, members): self.name, self.members = name, members

class Interpreter:
    def __init__(self, guard=None):
        self.guard = guard or PlaygroundGuard()
        self.guard.set_stage("CORE")
        self.globals = Environment()
        self.env = self.globals
        self.functions = {}
        self.modules = {}
        self._install_builtins()

    def _install_builtins(self):
        self.globals.define("TRUE", True)
        self.globals.define("FALSE", False)
        self.globals.define("NULL", None)
        builtins = {
            "LENGTH": len, "TO_TEXT": str, "TO_NUMBER": self.to_number,
            "TO_DECIMAL": float, "ABS": abs, "ROUND": round,
            "MIN": min, "MAX": max, "TYPE_OF": self.type_of,
        }
        for name, fn in builtins.items(): self.globals.define(name, fn)

    def to_number(self, value):
        try: return int(value)
        except (ValueError, TypeError): return float(value)

    def type_of(self, value):
        if isinstance(value, bool): return "BOOLEAN"
        if isinstance(value, int): return "NUMBER"
        if isinstance(value, float): return "DECIMAL"
        if isinstance(value, str): return "TEXT"
        if isinstance(value, list): return "LIST"
        if value is None: return "NULL"
        return "FUNCTION" if callable(value) else "OBJECT"

    def run(self, statements):
        try: self.execute_block(statements, self.globals)
        except StopSignal: pass

    def execute_block(self, statements, env):
        previous = self.env
        self.env = env
        try:
            for stmt in statements: self.execute(stmt)
        finally:
            self.env = previous

    def execute(self, s):
        kind = s[0]
        try:
            if kind == "let":
                self.env.define(s[1], self.evaluate(s[2]))
            elif kind == "set":
                self.env.set(s[1], self.evaluate(s[2]))
            elif kind == "display":
                print(self.evaluate(s[1]))
            elif kind == "ask":
                prompt = self.evaluate(s[1])
                self.env.define(s[2], input(str(prompt)))
            elif kind == "if":
                self.execute_block(s[2] if self.truthy(self.evaluate(s[1])) else s[3],
                                   Environment(self.env))
            elif kind == "repeat":
                count = self.evaluate(s[1])
                if isinstance(count, bool) or not isinstance(count, (int, float)) or count < 0 or int(count) != count:
                    raise ValueError("REPEAT requires a non-negative whole number")
                for _ in range(int(count)): self.execute_block(s[2], Environment(self.env))
            elif kind == "while":
                loops = 0
                while self.truthy(self.evaluate(s[1])):
                    loops += 1
                    if loops > 100000: raise ValueError("WHILE loop limit exceeded (100000 iterations)")
                    self.execute_block(s[2], Environment(self.env))
            elif kind == "function":
                self.functions[s[1]] = Function(s[1], s[2], s[3])
            elif kind == "call":
                args = [self.evaluate(x) for x in s[2]]
                self.call_function(s[1], args)
            elif kind == "return":
                raise ReturnSignal(None if s[1] is None else self.evaluate(s[1]))
            elif kind == "import":
                self.import_library(s[1])
            elif kind == "expr":
                self.evaluate(s[1])
            elif kind == "stop":
                raise StopSignal()
        except (ReturnSignal, StopSignal, SystemReloadSignal):
            raise
        except Exception as exc:
            tok = s[-1]
            raise RuntimeErrorSX(str(exc), getattr(tok, "filename", "<input>"),
                                 getattr(tok, "line", None), getattr(tok, "column", None)) from exc

    def evaluate(self, n):
        kind = n[0]
        if kind == "literal": return n[1]
        if kind == "name":
            try: return self.env.get(n[1])
            except NameError:
                if n[1] in self.functions: return self.functions[n[1]]
                raise
        if kind == "list": return [self.evaluate(x) for x in n[1]]
        if kind == "unary":
            v = self.evaluate(n[2])
            if n[1] == "NOT": return not self.truthy(v)
            if n[1] == "-": return -v
            return +v
        if kind == "binary":
            op = n[1]
            a = self.evaluate(n[2])
            if op == "AND": return self.truthy(a) and self.truthy(self.evaluate(n[3]))
            if op == "OR": return self.truthy(a) or self.truthy(self.evaluate(n[3]))
            b = self.evaluate(n[3])
            ops = {
                "+": lambda: a+b, "-": lambda: a-b, "*": lambda: a*b,
                "/": lambda: a/b, "%": lambda: a%b, "**": lambda: a**b,
                "==": lambda: a==b, "!=": lambda: a!=b,
                "<": lambda: a<b, ">": lambda: a>b,
                "<=": lambda: a<=b, ">=": lambda: a>=b,
                "IS NOT": lambda: a!=b, "IS": lambda: a==b,
            }
            if op not in ops: raise ValueError(f"Unsupported operator {op}")
            return ops[op]()
        if kind == "member":
            obj = self.evaluate(n[1])
            if isinstance(obj, Module):
                if n[2] not in obj.members: raise AttributeError(f"{obj.name} has no member {n[2]}")
                return obj.members[n[2]]
            if isinstance(obj, dict): return obj[n[2]]
            return getattr(obj, n[2])
        if kind == "index": return self.evaluate(n[1])[self.evaluate(n[2])]
        if kind == "invoke":
            fn = self.evaluate(n[1])
            args = [self.evaluate(x) for x in n[2]]
            if isinstance(fn, Function):
                return self.call_function(fn.name, args)
            if callable(fn): return fn(*args)
            raise TypeError("This value cannot be called")
        raise ValueError(f"Unknown expression node {kind}")

    def call_function(self, name, args):
        if name not in self.functions: raise NameError(f"Unknown function {name!r}")
        fn = self.functions[name]
        if len(args) != len(fn.params):
            raise TypeError(f"{name} expects {len(fn.params)} argument(s), received {len(args)}")
        local = Environment(self.globals)
        for p, v in zip(fn.params, args): local.define(p, v)
        try: self.execute_block(fn.body, local)
        except ReturnSignal as result: return result.value
        return None

    def truthy(self, value): return bool(value)

    def import_library(self, name):
        key = name.upper()
        if key in self.modules:
            self.globals.define(key, self.modules[key])
            return
        if key == "MATH":
            members = {k: getattr(math, k) for k in ("sqrt","floor","ceil","sin","cos","tan","pi","e","pow","factorial")}
            members["SQUARE_ROOT"] = math.sqrt
        elif key == "RANDOM":
            members = {"NUMBER": lambda low, high: random.randint(int(low), int(high)),
                       "CHOICE": random.choice, "SEED": random.seed}
        elif key == "TIME":
            members = {"SLEEP": time.sleep, "NOW": time.time}
        elif key == "TEXT":
            members = {"UPPER": lambda x: str(x).upper(), "LOWER": lambda x: str(x).lower(),
                       "TRIM": lambda x: str(x).strip(), "REPLACE": lambda x,a,b: str(x).replace(a,b)}
        elif key == "FILES":
            members = {
                "READ": lambda p: Path(str(p)).read_text(encoding="utf-8"),
                "WRITE": self.file_write,
                "EXISTS": lambda p: Path(str(p)).exists(),
            }
        elif key == "JSON":
            members = {"PARSE": json.loads, "STRINGIFY": json.dumps}
        else:
            # External libraries live in Libraries/<NAME>/__init__.py and expose EXPORTS.
            library_root = Path(__file__).resolve().parent.parent / "Libraries"
            library_file = library_root / key / "__init__.py"
            if not library_file.is_file():
                raise ImportError(f"Unknown Steven X library {name!r}")
            spec = importlib.util.spec_from_file_location(
                f"stevenx_library_{key}", library_file,
                submodule_search_locations=[str(library_file.parent)]
            )
            if spec is None or spec.loader is None:
                raise ImportError(f"Could not load Steven X library {name!r}")
            loaded = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = loaded
            spec.loader.exec_module(loaded)
            members = getattr(loaded, "EXPORTS", None)
            if not isinstance(members, dict):
                raise ImportError(f"Library {name!r} must define an EXPORTS dictionary")
        self.modules[key] = Module(key, members)
        self.globals.define(key, self.modules[key])

    def file_write(self, path, content):
        return self.guard.guarded_write(path, content)
