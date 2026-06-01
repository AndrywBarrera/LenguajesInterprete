from ..ast import *
from ..exceptions import _ParseException
from ..errors import ParseError
from ...lexer.tokens import TokenType


def _parse_statement(self):
    tok = self._peek()

    if tok.type == TokenType.LET:
        return _parse_let(self)
    if tok.type == TokenType.DEF:
        return _parse_funcdef(self)
    if tok.type == TokenType.IF:
        return _parse_if(self)
    if tok.type == TokenType.WHILE:
        return _parse_while(self)
    if tok.type == TokenType.RETURN:
        return _parse_return(self)
    if tok.type == TokenType.PRINT:
        return _parse_print(self)
    if tok.type in (TokenType.RBRACE, TokenType.EOF):
        return None

    expr = self._parse_expr()
    self._match(TokenType.SEMICOLON)
    return expr


def _parse_let(self):
    tok = self._advance()
    name_tok = self._expect(TokenType.IDENTIFIER)
    self._expect(TokenType.ASSIGN)
    value = self._parse_expr()
    self._match(TokenType.SEMICOLON)
    return AssignNode(name=name_tok.lexeme, value=value,
                      line=tok.line, column=tok.column)


def _parse_funcdef(self):
    tok = self._advance()
    name_tok = self._expect(TokenType.IDENTIFIER)
    self._expect(TokenType.LPAREN)
    params = _parse_params(self)
    self._expect(TokenType.RPAREN)
    body = _parse_block(self)
    return FuncDefNode(name=name_tok.lexeme, params=params, body=body,
                       line=tok.line, column=tok.column)


def _parse_params(self):
    params = []
    if self._check(TokenType.IDENTIFIER):
        params.append(self._advance().lexeme)
        while self._match(TokenType.COMMA):
            params.append(self._expect(TokenType.IDENTIFIER).lexeme)
    return params


def _parse_block(self):
    tok = self._expect(TokenType.LBRACE)
    stmts = []
    while not self._check(TokenType.RBRACE, TokenType.EOF):
        try:
            stmt = _parse_statement(self)
            if stmt:
                stmts.append(stmt)
        except _ParseException as exc:
            self.errors.append(exc.error)
            self._synchronize()
    self._expect(TokenType.RBRACE)
    return BlockNode(stmts=stmts, line=tok.line, column=tok.column)


def _parse_if(self):
    tok = self._advance()

    if self._check(TokenType.LBRACE, TokenType.EOF):
        if self._match(TokenType.LBRACE):

            depth = 1

            while depth > 0 and not self._check(TokenType.EOF):

                if self._match(TokenType.LBRACE):
                    depth += 1

                elif self._match(TokenType.RBRACE):
                    depth -= 1

                else:
                    self._advance()

        raise _ParseException(ParseError(
            "La sentencia 'if' requiere una condición",
            tok.line,
            tok.column
        ))

    condition = self._parse_expr()
    then_block = _parse_block(self)

    else_block = None

    if self._match(TokenType.ELSE):
        else_block = _parse_block(self)

    return IfNode(
        condition=condition,
        then_block=then_block,
        else_block=else_block,
        line=tok.line,
        column=tok.column
    )

def _parse_while(self):
    tok = self._advance()
    condition = self._parse_expr()
    body = _parse_block(self)
    return WhileNode(condition=condition, body=body,
                     line=tok.line, column=tok.column)


def _parse_return(self):
    tok = self._advance()
    expr = self._parse_expr()
    self._match(TokenType.SEMICOLON)
    return ReturnNode(expr=expr, line=tok.line, column=tok.column)


def _parse_print(self):
    tok = self._advance()
    self._expect(TokenType.LPAREN)
    
    args = []
    args.append(self._parse_expr())
    
    while self._match(TokenType.COMMA):
        args.append(self._parse_expr())
    
    self._expect(TokenType.RPAREN)
    self._match(TokenType.SEMICOLON)
    return PrintNode(args=args, line=tok.line, column=tok.column)