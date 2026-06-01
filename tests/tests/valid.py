import pytest
from tests.base import run_mathlite


class TestValidPrograms:

    def test_01_arithmetic_precedence(self):
        result = run_mathlite("print((3 + 4 * 2) / (1 - 5)^2)")
        assert result.errors == []
        assert float(result.output[0]) == pytest.approx(0.6875)

    def test_02_factorial_recursive(self):
        src = """
def factorial(n) {
    if n <= 1 {
        return 1
    }
    return n * factorial(n - 1)
}
print(factorial(5))
print(factorial(0))
"""
        result = run_mathlite(src)
        assert result.errors == []
        assert result.output == ["120", "1"]

    def test_03_while_sum(self):
        src = """
let n = 100
let suma = 0
let i = 1
while i <= n {
    let suma = suma + i
    let i = i + 1
}
print(suma)
"""
        result = run_mathlite(src)
        assert result.errors == []
        assert result.output[0] == "5050"

    def test_04_trig(self):
        result = run_mathlite("print(sqrt(9))")
        assert result.errors == []
        assert result.output[0] == "3"

    def test_05_function_call(self):
        src = """
def double(x) { return x * 2 }
def quad(x) { return double(double(x)) }
print(quad(3))
"""
        result = run_mathlite(src)
        assert result.output[0] == "12"

    def test_06_variables(self):
        result = run_mathlite("let x = 5\nprint(x)")
        assert result.output[0] == "5"

    def test_07_if_else(self):
        result = run_mathlite("let x = 10\nif x > 5 { print(1) } else { print(0) }")
        assert result.output[0] == "1"

    def test_08_boolean(self):
        result = run_mathlite("print(true and false)")
        assert result.output[0] == "false"

    def test_09_string(self):
        result = run_mathlite('print("hola")')
        assert result.output[0] == "hola"

    def test_10_builtins(self):
        result = run_mathlite("print(abs(-7))\nprint(floor(3.9))\nprint(ceil(3.1))")
        assert result.output == ["7", "3", "4"]