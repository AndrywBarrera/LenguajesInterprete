from tests.base import run_mathlite
from tests.helpers import errors_by_phase


class TestRuntimeErrors:

    def test_24_div_zero(self):
        result = run_mathlite("let x = 10 / 0")
        errors = errors_by_phase(result.errors, "ejecución")
        assert len(errors) >= 1

    def test_25_undefined_function(self):
        result = run_mathlite("f(1,2)")
        assert len(result.errors) >= 1