class MathLiteResult:
    def __init__(self):
        self.tokens   = []
        self.ast_text = ""
        self.ast_json = {}
        self.output   = []
        self.errors   = []
        self.success  = False

    def add_errors(self, errors):
        for err in errors:
            if hasattr(err, "to_dict"):
                self.errors.append(err.to_dict())
            else:
                self.errors.append(err)
 
 
    def to_dict(self):
        return {
            "tokens":   self.tokens,
            "ast_text": self.ast_text,
            "ast_json": self.ast_json,
            "output":   self.output,
            "errors":   self.errors,
            "success":  self.success,
        }