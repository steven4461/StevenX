class StevenXError(Exception):
    """Base class for language errors."""
    def __init__(self, message, filename="<input>", line=None, column=None):
        self.message = message
        self.filename = filename
        self.line = line
        self.column = column
        location = filename
        if line is not None:
            location += f":{line}"
            if column is not None:
                location += f":{column}"
        super().__init__(f"{location}: {message}")

class LexerError(StevenXError): pass
class ParseError(StevenXError): pass
class RuntimeErrorSX(StevenXError): pass
