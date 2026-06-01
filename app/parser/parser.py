from ..lexer.tokens import Token, TokenType
from .errors import ParseError
from .exceptions import _ParseException
from .ast import ProgramNode
from . import utils
from .grammar import statements, expressions


class Parser:

    def __init__(self, tokens: list[Token]):
        self.tokens  = [t for t in tokens if t.type != TokenType.ERROR]
        self.pos     = 0
        self.errors  = []

    # navegación
    def _peek(self): return utils._peek(self)
    def _advance(self): return utils._advance(self)
    def _check(self, *t): return utils._check(self, *t)
    def _match(self, *t): return utils._match(self, *t)
    def _expect(self, t, d=""): return utils._expect(self, t, d)

    # entrada
    def parse(self) -> ProgramNode:
        stmts = []
    
        while not self._check(TokenType.EOF):
        
            start = self.pos
    
            try:
                stmt = self._parse_statement()
    
                if stmt:
                    stmts.append(stmt)
    
            except _ParseException as exc:
                self.errors.append(exc.error)
                self._synchronize()
    
            # protección anti-loop infinito
            if self.pos == start:
                self._advance()
    
        return ProgramNode(stmts=stmts)

    def _synchronize(self):
        sync_tokens = {
            TokenType.LET, TokenType.DEF, TokenType.IF,
            TokenType.WHILE, TokenType.RETURN, TokenType.PRINT,
            TokenType.RBRACE, TokenType.EOF,
        }

        if not self._check(TokenType.EOF):   # ✅ FIX
            self._advance()

        while not self._check(TokenType.EOF):
            if self._check(*sync_tokens):
                break
            self._advance()

    # delegación
    def _parse_statement(self):
        return statements._parse_statement(self)

    def _parse_expr(self):
        return expressions._parse_expr(self)