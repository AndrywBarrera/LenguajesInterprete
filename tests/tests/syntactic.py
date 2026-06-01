from tests.base import run_mathlite
from tests.helpers import errors_by_phase


class TestSyntacticErrors:

    def test_15_unclosed_paren(self):
        result = run_mathlite("print((3 + 4")
        assert len(errors_by_phase(result.errors, "sintáctico")) >= 1

    def test_16_missing_braces(self):
        result = run_mathlite("def f(x) return x")
        assert len(errors_by_phase(result.errors, "sintáctico")) >= 1

    def test_17_if_no_condition(self):
        result = run_mathlite("if { print(1) }")
        assert len(errors_by_phase(result.errors, "sintáctico")) >= 1

    def test_18_missing_equals(self):
        result = run_mathlite("let x 5")
        assert len(errors_by_phase(result.errors, "sintáctico")) >= 1

    def test_19_unclosed_block(self):
        result = run_mathlite("if true { print(1)")
        assert len(errors_by_phase(result.errors, "sintáctico")) >= 1