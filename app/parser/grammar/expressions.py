from ..ast import *
from ...lexer.tokens import TokenType
from ..exceptions import _ParseException
from ..errors import ParseError

# ------------------------------------------------------------------ #
#  Expresiones (precedencia ascendente)                              #
# ------------------------------------------------------------------ #

def _parse_expr(self) -> ASTNode:
    """expr ::= or_expr"""
    return _parse_or(self)


def _parse_or(self) -> ASTNode:
    """or_expr ::= and_expr ('or' and_expr)*"""
    left = _parse_and(self)
    while self._check(TokenType.OR):
        op_tok = self._advance()
        right = _parse_and(self)
        left = BinOpNode(op="or", left=left, right=right,
                         line=op_tok.line, column=op_tok.column)
    return left


def _parse_and(self) -> ASTNode:
    """and_expr ::= not_expr ('and' not_expr)*"""
    left = _parse_not(self)
    while self._check(TokenType.AND):
        op_tok = self._advance()
        right = _parse_not(self)
        left = BinOpNode(op="and", left=left, right=right,
                         line=op_tok.line, column=op_tok.column)
    return left


def _parse_not(self) -> ASTNode:
    """not_expr ::= 'not' not_expr | cmp_expr"""
    if self._check(TokenType.NOT):
        tok = self._advance()
        operand = _parse_not(self)
        return UnaryNode(op="not", operand=operand,
                         line=tok.line, column=tok.column)
    return _parse_comparison(self)


def _parse_comparison(self) -> ASTNode:
    """cmp_expr ::= add_expr ((==|!=|<|>|<=|>=) add_expr)*"""
    left = _parse_addition(self)

    cmp_ops = {
        TokenType.EQ: "==",
        TokenType.NEQ: "!=",
        TokenType.LT: "<",
        TokenType.GT: ">",
        TokenType.LTE: "<=",
        TokenType.GTE: ">=",
    }

    while self._check(*cmp_ops):
        op_tok = self._advance()
        right = _parse_addition(self)
        left = BinOpNode(
            op=cmp_ops[op_tok.type],
            left=left,
            right=right,
            line=op_tok.line,
            column=op_tok.column
        )

    return left


def _parse_addition(self) -> ASTNode:
    """add_expr ::= mul_expr ((+|-) mul_expr)*"""
    left = _parse_multiplication(self)

    while self._check(TokenType.PLUS, TokenType.MINUS):
        op_tok = self._advance()
        right = _parse_multiplication(self)
        left = BinOpNode(
            op=op_tok.lexeme,
            left=left,
            right=right,
            line=op_tok.line,
            column=op_tok.column
        )

    return left


def _parse_multiplication(self) -> ASTNode:
    """mul_expr ::= pow_expr ((*|/|%) pow_expr)*"""
    left = _parse_power(self)

    while self._check(TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
        op_tok = self._advance()
        right = _parse_power(self)
        left = BinOpNode(
            op=op_tok.lexeme,
            left=left,
            right=right,
            line=op_tok.line,
            column=op_tok.column
        )

    return left


def _parse_power(self) -> ASTNode:
    """pow_expr ::= unary ('^' unary)*  (asociatividad derecha)"""
    base = _parse_unary(self)

    if self._check(TokenType.CARET):
        op_tok = self._advance()
        exp = _parse_power(self)  # recursión derecha
        return BinOpNode(
            op="^",
            left=base,
            right=exp,
            line=op_tok.line,
            column=op_tok.column
        )

    return base


def _parse_unary(self) -> ASTNode:
    """unary ::= '-' unary | primary"""
    if self._check(TokenType.MINUS):
        tok = self._advance()
        operand = _parse_unary(self)
        return UnaryNode(
            op="-",
            operand=operand,
            line=tok.line,
            column=tok.column
        )

    return _parse_primary(self)


def _parse_primary(self) -> ASTNode:
    """
    primary ::= NUMBER | STRING | BOOL | FUNC_CALL
              | ID ('(' args ')')? | '(' expr ')'
    """
    tok = self._peek()

    # INTEGER
    if tok.type == TokenType.INTEGER:
        self._advance()
        return NumberNode(
            value=int(tok.lexeme),
            line=tok.line,
            column=tok.column
        )

    # REAL
    if tok.type == TokenType.REAL:
        self._advance()
        return NumberNode(
            value=float(tok.lexeme),
            line=tok.line,
            column=tok.column
        )

    # STRING
    if tok.type == TokenType.STRING:
        self._advance()
        return StringNode(
            value=tok.lexeme,
            line=tok.line,
            column=tok.column
        )

    # BOOL
    if tok.type in (TokenType.TRUE, TokenType.FALSE):
        self._advance()
        return BoolNode(
            value=(tok.type == TokenType.TRUE),
            line=tok.line,
            column=tok.column
        )

    # (expr)
    if tok.type == TokenType.LPAREN:
        self._advance()
        expr = self._parse_expr()
        self._expect(TokenType.RPAREN, ")")
        return expr

    # FUNCIONES
    BUILTIN_FUNCS = {
        TokenType.SIN, TokenType.COS, TokenType.TAN,
        TokenType.SQRT, TokenType.LOG, TokenType.ABS,
        TokenType.FLOOR, TokenType.CEIL,
    }

    if tok.type in BUILTIN_FUNCS or (
        tok.type == TokenType.IDENTIFIER and
        self.pos + 1 < len(self.tokens) and
        self.tokens[self.pos + 1].type == TokenType.LPAREN
    ):
        self._advance()
        self._expect(TokenType.LPAREN, "(")
        args = _parse_args(self)
        self._expect(TokenType.RPAREN, ")")
        return FuncCallNode(
            name=tok.lexeme,
            args=args,
            line=tok.line,
            column=tok.column
        )

    # VARIABLE
    if tok.type == TokenType.IDENTIFIER:
        self._advance()
        return VarNode(
            name=tok.lexeme,
            line=tok.line,
            column=tok.column
        )

    # ERROR
    raise _ParseException(ParseError(
        f"Token inesperado '{tok.lexeme or tok.type.name}' en expresión",
        tok.line, tok.column
    ))


def _parse_args(self) -> list[ASTNode]:
    """args ::= (expr (',' expr)*)?"""
    args = []

    if not self._check(TokenType.RPAREN):
        args.append(_parse_expr(self))
        while self._match(TokenType.COMMA):
            args.append(_parse_expr(self))

    return args