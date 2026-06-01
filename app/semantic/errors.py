# ------------------------------------------------------------------ #
#  Errores semánticos
# ------------------------------------------------------------------ #

class SemanticError:
    def __init__(self, code: str, message: str, line: int, column: int):
        self.code    = code
        self.message = message
        self.line    = line
        self.column  = column

    def to_dict(self):
        return {
            "phase":   "semántico",
            "code":    self.code,
            "message": self.message,
            "line":    self.line,
            "column":  self.column,
        }