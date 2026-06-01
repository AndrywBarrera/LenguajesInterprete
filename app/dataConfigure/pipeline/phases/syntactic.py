from app.parser import Parser
from app.parser.ast import ast_to_text

def run_syntactic(tokens):
    parser = Parser(tokens)
    program = parser.parse()

    return {
        "program": program,
        "ast_text": ast_to_text(program) if program else "",
        "ast_json": program.to_dict() if program else {},
        "errors": parser.errors
    }