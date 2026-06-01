from app.lexer.lexer import Lexer


class TestLexicalErrors:

    def test_11_invalid_char(self):
        lexer = Lexer("let x = @ 5")
        lexer.tokenize()
        assert len(lexer.errors) >= 1

    def test_12_invalid_hash(self):
        lexer = Lexer("let x = #10")
        lexer.tokenize()
        assert len(lexer.errors) >= 1

    def test_13_unterminated_string(self):
        lexer = Lexer('let s = "hola')
        lexer.tokenize()
        assert len(lexer.errors) >= 1

    def test_14_multiple_errors(self):
        lexer = Lexer("let x = @ + # 5")
        lexer.tokenize()
        assert len(lexer.errors) >= 2