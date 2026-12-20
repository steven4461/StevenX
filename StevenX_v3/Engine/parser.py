from .errors import ParseError

class Parser:
    def __init__(self, tokens, filename="<input>"):
        self.tokens = tokens
        self.filename = filename
        self.i = 0

    def cur(self): return self.tokens[self.i]
    def at(self, kind, value=None):
        t = self.cur()
        return t.kind == kind and (value is None or (isinstance(t.value, str) and t.value.upper() == value))
    def advance(self):
        t = self.cur()
        if t.kind != "EOF": self.i += 1
        return t
    def match(self, kind, value=None):
        if self.at(kind, value): return self.advance()
        return None
    def expect(self, kind, value=None, message=None):
        if self.at(kind, value): return self.advance()
        t = self.cur()
        want = message or (value if value is not None else kind)
        raise ParseError(f"Expected {want}, got {t.value!r}", self.filename, t.line, t.column)
    def word(self, value): return self.match("IDENT", value) is not None
    def expect_word(self, value):
        return self.expect("IDENT", value, value)
    def skip_lines(self):
        while self.match("NEWLINE"): pass
    def end_line(self):
        if not self.at("NEWLINE") and not self.at("EOF"):
            t = self.cur()
            raise ParseError("Unexpected text after statement", self.filename, t.line, t.column)
        self.skip_lines()

    def parse(self):
        self.skip_lines()
        body = []
        if self.word("PROGRAM"):
            if self.at("IDENT"): self.advance()
            self.end_line()
            body = self.block({("END", "PROGRAM")})
            self.expect_word("END"); self.expect_word("PROGRAM")
            if self.at("IDENT"): self.advance()
            self.end_line()
        else:
            body = self.block(set())
        self.skip_lines()
        self.expect("EOF")
        return body

    def block(self, stops):
        statements = []
        self.skip_lines()
        while not self.at("EOF"):
            if self.cur().kind == "IDENT":
                w = self.cur().value.upper()
                nxt = self.tokens[min(self.i+1, len(self.tokens)-1)]
                if (w, nxt.value.upper() if isinstance(nxt.value, str) else None) in stops:
                    break
            statements.append(self.statement())
            self.skip_lines()
        return statements

    def statement(self):
        t = self.expect("IDENT", message="statement")
        cmd = t.value.upper()
        if cmd == "LET":
            name = self.expect("IDENT", message="variable name").value
            self.expect_word("BE")
            expr = self.expression()
            self.end_line()
            return ("let", name, expr, t)
        if cmd == "SET":
            name = self.expect("IDENT", message="variable name").value
            self.expect_word("TO")
            expr = self.expression()
            self.end_line()
            return ("set", name, expr, t)
        if cmd == "DISPLAY":
            expr = self.expression()
            self.end_line()
            return ("display", expr, t)
        if cmd == "ASK":
            prompt = self.expression()
            self.expect_word("AND"); self.expect_word("STORE"); self.expect_word("IN")
            name = self.expect("IDENT", message="variable name").value
            self.end_line()
            return ("ask", prompt, name, t)
        if cmd == "IF":
            condition = self.expression()
            self.expect_word("THEN")
            self.end_line()
            yes = self.block({("ELSE", None), ("END", "IF")})
            no = []
            if self.word("ELSE"):
                self.end_line()
                no = self.block({("END", "IF")})
            self.expect_word("END"); self.expect_word("IF")
            self.end_line()
            return ("if", condition, yes, no, t)
        if cmd == "REPEAT":
            count = self.expression()
            self.expect_word("TIMES")
            self.end_line()
            body = self.block({("END", "REPEAT")})
            self.expect_word("END"); self.expect_word("REPEAT")
            self.end_line()
            return ("repeat", count, body, t)
        if cmd == "WHILE":
            condition = self.expression()
            self.expect_word("DO")
            self.end_line()
            body = self.block({("END", "WHILE")})
            self.expect_word("END"); self.expect_word("WHILE")
            self.end_line()
            return ("while", condition, body, t)
        if cmd == "FUNCTION":
            name = self.expect("IDENT", message="function name").value
            params = []
            if self.word("WITH"):
                params.append(self.expect("IDENT", message="parameter name").value)
                while self.match(","):
                    params.append(self.expect("IDENT", message="parameter name").value)
            self.end_line()
            body = self.block({("END", "FUNCTION")})
            self.expect_word("END"); self.expect_word("FUNCTION")
            self.end_line()
            return ("function", name, params, body, t)
        if cmd == "CALL":
            name = self.expect("IDENT", message="function name").value
            args = []
            if self.word("WITH"):
                args.append(self.expression())
                while self.match(","):
                    args.append(self.expression())
            self.end_line()
            return ("call", name, args, t)
        if cmd == "RETURN":
            expr = None if self.at("NEWLINE") or self.at("EOF") else self.expression()
            self.end_line()
            return ("return", expr, t)
        if cmd == "IMPORT":
            name = self.expect("IDENT", message="library name").value
            self.end_line()
            return ("import", name, t)
        if cmd == "STOP":
            self.end_line()
            return ("stop", t)
        # Allow standalone expression statements such as picture.RECT(...)
        self.i -= 1
        expr = self.expression()
        self.end_line()
        return ("expr", expr, t)

    # Pratt expression parser
    PRECEDENCE = {"OR":1, "AND":2, "==":3, "!=":3, "<":3, ">":3, "<=":3, ">=":3,
                  "IS":3, "+":4, "-":4, "*":5, "/":5, "%":5, "**":6}

    def expression(self, min_prec=0):
        left = self.prefix()
        while True:
            tok = self.cur()
            op = tok.value.upper() if tok.kind == "IDENT" else tok.value
            if tok.kind == "IDENT" and op not in ("AND", "OR", "IS"):
                break
            if tok.kind != "OP" and op not in ("AND", "OR", "IS"):
                break
            prec = self.PRECEDENCE.get(op, -1)
            if prec < min_prec: break
            self.advance()
            if op == "IS":
                if self.word("NOT"): op = "IS NOT"
                elif self.word("GREATER"):
                    self.expect_word("THAN"); op = ">"
                elif self.word("LESS"):
                    self.expect_word("THAN"); op = "<"
                else: op = "=="
            right = self.expression(prec + (0 if op == "**" else 1))
            left = ("binary", op, left, right, tok)
        return left

    def prefix(self):
        tok = self.advance()
        if tok.kind == "NUMBER" or tok.kind == "STRING":
            node = ("literal", tok.value, tok)
        elif tok.kind == "IDENT":
            word = tok.value.upper()
            if word in ("TRUE", "FALSE"):
                node = ("literal", word == "TRUE", tok)
            elif word == "NOT":
                node = ("unary", "NOT", self.expression(7), tok)
            else:
                node = ("name", tok.value, tok)
        elif tok.kind == "OP" and tok.value in ("-", "+"):
            node = ("unary", tok.value, self.expression(7), tok)
        elif tok.kind == "(":
            node = self.expression()
            self.expect(")")
        elif tok.kind == "[":
            items = []
            if not self.at("]"):
                items.append(self.expression())
                while self.match(","): items.append(self.expression())
            self.expect("]")
            node = ("list", items, tok)
        else:
            raise ParseError(f"Expected an expression, got {tok.value!r}", self.filename, tok.line, tok.column)

        while True:
            if self.at("("):
                call_tok = self.advance()
                args = []
                if not self.at(")"):
                    args.append(self.expression())
                    while self.match(","): args.append(self.expression())
                self.expect(")")
                node = ("invoke", node, args, call_tok)
            elif self.match("."):
                attr = self.expect("IDENT", message="member name")
                node = ("member", node, attr.value, attr)
            elif self.at("["):
                idx_tok = self.advance()
                index = self.expression()
                self.expect("]")
                node = ("index", node, index, idx_tok)
            else:
                break
        return node
