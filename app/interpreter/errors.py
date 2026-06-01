class RuntimeError_:
    def __init__(self, message: str, line: int = 0, column: int = 0):
        self.message = message
        self.line    = line
        self.column  = column

    def to_dict(self):
        return {
            "phase":   "ejecución",
            "message": self.message,
            "line":    self.line,
            "column":  self.column,
        }


class _RuntimeException(Exception):
    def __init__(self, error: RuntimeError_):
        self.error = error