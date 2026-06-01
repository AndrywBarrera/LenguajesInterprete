"""
MathLite - Definición de Tokens
Módulo: Analizador Léxico - Categorías de Tokens
"""
from enum import Enum, auto


class TokenType(Enum):
    # Literales
    INTEGER    = auto()
    REAL       = auto()
    STRING     = auto()
    BOOL       = auto()

    # Identificadores y palabras reservadas
    IDENTIFIER = auto()
    LET        = auto()
    DEF        = auto()
    IF         = auto()
    ELSE       = auto()
    WHILE      = auto()
    RETURN     = auto()
    PRINT      = auto()
    TRUE       = auto()
    FALSE      = auto()

    # Funciones matemáticas integradas
    SIN   = auto()
    COS   = auto()
    TAN   = auto()
    SQRT  = auto()
    LOG   = auto()
    ABS   = auto()
    FLOOR = auto()
    CEIL  = auto()

    # Operadores aritméticos
    PLUS    = auto()  # +
    MINUS   = auto()  # -
    STAR    = auto()  # *
    SLASH   = auto()  # /
    PERCENT = auto()  # %
    CARET   = auto()  # ^

    # Operadores relacionales
    EQ  = auto()  # ==
    NEQ = auto()  # !=
    LT  = auto()  # <
    GT  = auto()  # >
    LTE = auto()  # <=
    GTE = auto()  # >=

    # Operadores lógicos
    AND = auto()
    OR  = auto()
    NOT = auto()

    # Asignación
    ASSIGN = auto()  # =

    # Delimitadores
    LPAREN    = auto()  # (
    RPAREN    = auto()  # )
    LBRACE    = auto()  # {
    RBRACE    = auto()  # }
    COMMA     = auto()  # ,
    SEMICOLON = auto()  # ;

    # Especiales
    EOF       = auto()
    ERROR     = auto()


RESERVED_WORDS = {
    "let":   TokenType.LET,
    "def":   TokenType.DEF,
    "if":    TokenType.IF,
    "else":  TokenType.ELSE,
    "while": TokenType.WHILE,
    "return":TokenType.RETURN,
    "print": TokenType.PRINT,
    "true":  TokenType.TRUE,
    "false": TokenType.FALSE,
    "and":   TokenType.AND,
    "or":    TokenType.OR,
    "not":   TokenType.NOT,
    # Funciones matemáticas integradas
    "sin":   TokenType.SIN,
    "cos":   TokenType.COS,
    "tan":   TokenType.TAN,
    "sqrt":  TokenType.SQRT,
    "log":   TokenType.LOG,
    "abs":   TokenType.ABS,
    "floor": TokenType.FLOOR,
    "ceil":  TokenType.CEIL,
}


class Token:
    """Representa un token con su tipo, lexema y posición en el código fuente."""

    def __init__(self, token_type: TokenType, lexeme: str, line: int, column: int):
        self.type    = token_type
        self.lexeme  = lexeme
        self.line    = line
        self.column  = column

    def __repr__(self):
        return (
            f"Token({self.type.name}, '{self.lexeme}', "
            f"línea={self.line}, col={self.column})"
        )

    def to_dict(self):
        return {
            "type":    self.type.name,
            "lexeme":  self.lexeme,
            "line":    self.line,
            "column":  self.column,
        }
