from ..lexer.tokens import Token, TokenType
from .exceptions import _ParseException
from .errors import ParseError


def _peek(self):
    if self.pos < len(self.tokens):
        return self.tokens[self.pos]
    last = self.tokens[-1] if self.tokens else Token(TokenType.EOF, "", 1, 1)
    return Token(TokenType.EOF, "", last.line, last.column)


def _advance(self):
    tok = _peek(self)  
    if tok.type != TokenType.EOF:
        self.pos += 1
    return tok


def _check(self, *types):
    return _peek(self).type in types


def _match(self, *types):
    if _check(self, *types):
        return _advance(self)
    return None


def _expect(self, ttype, description=""):
    tok = _peek(self)
    if tok.type == ttype:
        return _advance(self)
    desc = description or ttype.name
    raise _ParseException(ParseError(
        f"Se esperaba '{desc}' pero se encontró '{tok.lexeme or tok.type.name}'",
        tok.line, tok.column
    ))