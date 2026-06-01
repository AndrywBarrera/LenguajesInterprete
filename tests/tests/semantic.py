from tests.base import run_mathlite
from tests.helpers import errors_by_phase


class TestSemanticErrors:

    def test_20_undeclared(self):
        result = run_mathlite("print(x)")
        errors = errors_by_phase(result.errors, "semántico")
        assert any("SE-01" in e["code"] for e in errors)

    def test_21_arity(self):
        result = run_mathlite("def f(x,y){return x+y}\nprint(f(1))")
        errors = errors_by_phase(result.errors, "semántico")
        assert any("SE-04" in e["code"] for e in errors)

    def test_22_types(self):
        result = run_mathlite('"hola" + 5')
        errors = errors_by_phase(result.errors, "semántico")
        assert any("SE-05" in e["code"] for e in errors)

    def test_23_return(self):
        result = run_mathlite("return 5")
        errors = errors_by_phase(result.errors, "semántico")
        assert any("SE-06" in e["code"] for e in errors)