"""
MathLite - Analizador Léxico (Lexer)
Fase 2: Tokenización del código fuente con recuperación de errores.
Cada token incluye: tipo, lexema, línea y columna.
Los errores léxicos se reportan sin abortar el análisis.
"""
from .tokens import Token, TokenType, RESERVED_WORDS


class LexerError:
    def __init__(self, message: str, line: int, column: int, lexeme: str = ""):
        self.message = message
        self.line    = line
        self.column  = column
        self.lexeme  = lexeme

    def to_dict(self):
        return {
            "phase":   "léxico",
            "message": self.message,
            "line":    self.line,
            "column":  self.column,
            "lexeme":  self.lexeme,
        }


class Lexer:
    """
    Analizador léxico para MathLite.
    Implementa un autómata finito determinista (AFD) manual que
    reconoce todos los tokens del lenguaje.
    """

    def __init__(self, source: str):
        self.source  = source
        self.pos     = 0
        self.line    = 1
        self.column  = 1
        self.errors: list[LexerError] = []
        self._tokens: list[Token] | None = None

    # ------------------------------------------------------------------ #
    #  API pública                                                         #
    # ------------------------------------------------------------------ #

    def tokenize(self) -> list[Token]:
        """Devuelve la lista completa de tokens (sin EOF)."""
        if self._tokens is not None:
            return self._tokens
        tokens = []
        while True:
            tok = self._next_token()
            if tok.type == TokenType.EOF:
                tokens.append(tok)
                break
            if tok.type != TokenType.ERROR:
                tokens.append(tok)
        self._tokens = tokens
        return tokens

    # ------------------------------------------------------------------ #
    #  Helpers de navegación                                               #
    # ------------------------------------------------------------------ #

    def _peek(self, offset: int = 0) -> str:
        idx = self.pos + offset
        return self.source[idx] if idx < len(self.source) else "\0"

    def _advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line  += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    def _current_pos(self):
        return self.line, self.column

    # ------------------------------------------------------------------ #
    #  Saltar espacios y comentarios                                       #
    # ------------------------------------------------------------------ #

    def _skip_whitespace_and_comments(self):
        while self.pos < len(self.source):
            ch = self._peek()
            if ch in (" ", "\t", "\r", "\n"):
                self._advance()
            elif ch == "-" and self._peek(1) == "-":
                # Comentario de línea: consumir hasta fin de línea
                while self.pos < len(self.source) and self._peek() != "\n":
                    self._advance()
            else:
                break

    # ------------------------------------------------------------------ #
    #  Reconocimiento de tokens individuales                               #
    # ------------------------------------------------------------------ #

    def _next_token(self) -> Token:
        self._skip_whitespace_and_comments()

        if self.pos >= len(self.source):
            return Token(TokenType.EOF, "", self.line, self.column)

        line, col = self._current_pos()
        ch = self._peek()

        # Identificadores y palabras reservadas
        if ch.isalpha() or ch == "_":
            return self._read_identifier(line, col)

        # Números (entero o real)
        if ch.isdigit():
            return self._read_number(line, col)

        # Cadenas de texto
        if ch == '"':
            return self._read_string(line, col)

        # Operadores y delimitadores
        return self._read_operator_or_delimiter(line, col)

    def _read_identifier(self, line: int, col: int) -> Token:
        """
        AFD para identificadores: [a-zA-Z_][a-zA-Z0-9_]*
        También reconoce palabras reservadas y funciones integradas.
        """
        lexeme = []
        while self.pos < len(self.source) and (
            self._peek().isalnum() or self._peek() == "_"
        ):
            lexeme.append(self._advance())
        word = "".join(lexeme)
        tok_type = RESERVED_WORDS.get(word, TokenType.IDENTIFIER)
        return Token(tok_type, word, line, col)

    def _read_number(self, line: int, col: int) -> Token:
        """
        AFD para números:
          - Entero:  [0-9]+
          - Real:    [0-9]+ '.' [0-9]+
        """
        lexeme = []
        while self.pos < len(self.source) and self._peek().isdigit():
            lexeme.append(self._advance())

        if self._peek() == "." and self._peek(1).isdigit():
            lexeme.append(self._advance())  # punto decimal
            while self.pos < len(self.source) and self._peek().isdigit():
                lexeme.append(self._advance())
            return Token(TokenType.REAL, "".join(lexeme), line, col)

        return Token(TokenType.INTEGER, "".join(lexeme), line, col)

    def _read_string(self, line: int, col: int) -> Token:
        """
        Reconoce literales de cadena: '"' .* '"'
        Reporta error si la cadena no tiene comilla de cierre.
        """
        self._advance()  # consume '"' inicial
        lexeme = []
        while self.pos < len(self.source) and self._peek() != '"':
            if self._peek() == "\n":
                break
            lexeme.append(self._advance())

        if self.pos >= len(self.source) or self._peek() == "\n":
            err = LexerError(
                f"Cadena sin comilla de cierre",
                line, col, '"' + "".join(lexeme)
            )
            self.errors.append(err)
            return Token(TokenType.ERROR, "".join(lexeme), line, col)

        self._advance()  # consume '"' de cierre
        return Token(TokenType.STRING, "".join(lexeme), line, col)

    def _read_operator_or_delimiter(self, line: int, col: int) -> Token:
        """Reconoce operadores de uno o dos caracteres y delimitadores."""
        ch = self._advance()

        # Operadores de dos caracteres
        nxt = self._peek()
        if ch == "=" and nxt == "=":
            self._advance()
            return Token(TokenType.EQ, "==", line, col)
        if ch == "!" and nxt == "=":
            self._advance()
            return Token(TokenType.NEQ, "!=", line, col)
        if ch == "<" and nxt == "=":
            self._advance()
            return Token(TokenType.LTE, "<=", line, col)
        if ch == ">" and nxt == "=":
            self._advance()
            return Token(TokenType.GTE, ">=", line, col)

        # Operadores de un carácter
        single = {
            "+": TokenType.PLUS,
            "-": TokenType.MINUS,
            "*": TokenType.STAR,
            "/": TokenType.SLASH,
            "%": TokenType.PERCENT,
            "^": TokenType.CARET,
            "<": TokenType.LT,
            ">": TokenType.GT,
            "=": TokenType.ASSIGN,
            "(": TokenType.LPAREN,
            ")": TokenType.RPAREN,
            "{": TokenType.LBRACE,
            "}": TokenType.RBRACE,
            ",": TokenType.COMMA,
            ";": TokenType.SEMICOLON,
        }
        if ch in single:
            return Token(single[ch], ch, line, col)

        # Carácter inválido — error léxico con recuperación
        err = LexerError(
            f"Carácter inesperado '{ch}'",
            line, col, ch
        )
        self.errors.append(err)
        return Token(TokenType.ERROR, ch, line, col)
