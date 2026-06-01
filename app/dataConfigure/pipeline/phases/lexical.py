from app.lexer import Lexer


def run_lexical(source: str):
    lexer = Lexer(source)
    tokens = lexer.tokenize()

    return {
        "tokens": [t.to_dict() for t in tokens],
        "raw_tokens": tokens,
        "errors": lexer.errors
    }