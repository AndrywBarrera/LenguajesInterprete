from tests.base import run_mathlite


class TestAST:

    def test_ast_structure(self):
        result = run_mathlite("let x = 3 + 4 * 2")
        assert "AssignNode" in result.ast_text
        assert "BinOpNode" in result.ast_text

    def test_ast_json(self):
        result = run_mathlite("let x = 5")
        assert result.ast_json["node"] == "ProgramNode"
        assert len(result.ast_json["stmts"]) == 1
        assert result.ast_json["stmts"][0]["node"] == "AssignNode"