class ParseError:
    def __init__(self, message: str, line: int, column: int):
        self.message = message
        self.line    = line
        self.column  = column

    def to_dict(self):
        return {
            "phase":   "sintáctico",
            "message": self.message,
            "line":    self.line,
            "column":  self.column,
        }