from dataclasses import dataclass
from .errors import LexerError

@dataclass
class Token:
    kind: str
    value: object
    line: int
    column: int
    filename: str = "<input>"

class Lexer:
    def __init__(self, source, filename="<input>"):
        self.source = source
        self.filename = filename
        self.i = 0
        self.line = 1
        self.col = 1
        self.tokens = []

    def peek(self, offset=0):
        p = self.i + offset
        return self.source[p] if p < len(self.source) else "\0"

    def advance(self):
        ch = self.peek()
        self.i += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def add(self, kind, value, line=None, col=None):
        self.tokens.append(Token(kind, value, line or self.line, col or self.col, self.filename))

    def tokenize(self):
        while self.peek() != "\0":
            ch = self.peek()
            if ch in " \t\r":
                self.advance()
                continue
            if ch == "\n" or ch == ";":
                line, col = self.line, self.col
                self.advance()
                self.add("NEWLINE", "\n", line, col)
                continue
            if ch == "#" or (ch == "/" and self.peek(1) == "/"):
                while self.peek() not in ("\n", "\0"):
                    self.advance()
                continue
            if ch == '"':
                self.string()
                continue
            if ch.isdigit():
                self.number()
                continue
            if ch.isalpha() or ch == "_":
                self.identifier()
                continue
            line, col = self.line, self.col
            two = ch + self.peek(1)
            if two in ("==", "!=", "<=", ">=", "**"):
                self.advance(); self.advance()
                self.add("OP", two, line, col)
                continue
            if ch in "+-*/%=<>":
                self.advance()
                self.add("OP", ch, line, col)
                continue
            if ch in "(),[].":
                self.advance()
                self.add(ch, ch, line, col)
                continue
            raise LexerError(f"Unexpected character {ch!r}", self.filename, line, col)
        self.add("EOF", None, self.line, self.col)
        return self.tokens

    def string(self):
        line, col = self.line, self.col
        self.advance()
        out = []
        while self.peek() not in ('"', "\0"):
            ch = self.advance()
            if ch == "\\":
                esc = self.advance()
                mapping = {"n":"\n", "t":"\t", "r":"\r", '"':'"', "\\":"\\"}
                if esc not in mapping:
                    raise LexerError(f"Unknown escape sequence \\{esc}", self.filename, self.line, self.col)
                out.append(mapping[esc])
            else:
                out.append(ch)
        if self.peek() != '"':
            raise LexerError("Unterminated string", self.filename, line, col)
        self.advance()
        self.add("STRING", "".join(out), line, col)

    def number(self):
        line, col = self.line, self.col
        start = self.i
        while self.peek().isdigit():
            self.advance()
        is_float = False
        if self.peek() == "." and self.peek(1).isdigit():
            is_float = True
            self.advance()
            while self.peek().isdigit():
                self.advance()
        raw = self.source[start:self.i]
        self.add("NUMBER", float(raw) if is_float else int(raw), line, col)

    def identifier(self):
        line, col = self.line, self.col
        start = self.i
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()
        self.add("IDENT", self.source[start:self.i], line, col)
