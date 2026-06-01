"""
MathLite - Intérprete (Evaluador del AST)
Fase 5: Recorre el AST mediante patrón Visitor y evalúa cada nodo.
Mantiene entorno de ejecución separado por función.
Soporta REPL y ejecución completa.
"""

from ..parser.ast import *

from .environment import Environment
from .errors import RuntimeError_, _RuntimeException
from .signals import _ReturnSignal
from .builtins import BUILTIN_MATH


class Interpreter:
    """
    Intérprete para MathLite.
    Implementa el patrón Visitor sobre el AST.
    """

    def __init__(self):
        self.global_env   = Environment()
        self._functions: dict[str, FuncDefNode] = {}
        self.output:  list[str]           = []
        self.errors:  list[RuntimeError_] = []
        self._max_iterations = 10_000

    # ------------------------------------------------------------------ #
    #  API pública                                                        #
    # ------------------------------------------------------------------ #

    def run(self, program: ProgramNode):
        """Ejecuta un programa completo."""
        self.output  = []
        self.errors  = []

        # Registrar funciones
        for stmt in program.stmts:
            if isinstance(stmt, FuncDefNode):
                self._functions[stmt.name] = stmt

        # Ejecutar
        for stmt in program.stmts:
            try:
                try:
                    self._eval(stmt, self.global_env)

                except RecursionError:
                    raise _RuntimeException(
                        RuntimeError_(
                            "Desbordamiento de pila: posible recursión infinita"
                        )
                    )
            except _ReturnSignal:
                pass
            except _RuntimeException as exc:
                self.errors.append(exc.error)

    def run_line(self, node: ASTNode) -> str:
        """
        Modo REPL: evalúa un único nodo y retorna el resultado.
        """
        try:
            if isinstance(node, FuncDefNode):
                self._functions[node.name] = node
                return f"Función '{node.name}' definida."

            result = self._eval(node, self.global_env)
            return str(result) if result is not None else ""

        except _RuntimeException as exc:
            self.errors.append(exc.error)
            return f"[Error] {exc.error.message}"

    # ------------------------------------------------------------------ #
    #  Evaluación                                                         #
    # ------------------------------------------------------------------ #

    def _eval(self, node: ASTNode, env: Environment):
        if node is None:
            return None

        method = getattr(self, f"_eval_{type(node).__name__}", self._generic_eval)
        return method(node, env)

    def _generic_eval(self, node: ASTNode, env: Environment):
        return None

    # ---------------------- NODOS BÁSICOS ----------------------------- #

    def _eval_ProgramNode(self, node: ProgramNode, env: Environment):
        for stmt in node.stmts:
            self._eval(stmt, env)

    def _eval_NumberNode(self, node: NumberNode, env: Environment):
        return node.value

    def _eval_StringNode(self, node: StringNode, env: Environment):
        return node.value

    def _eval_BoolNode(self, node: BoolNode, env: Environment):
        return node.value

    def _eval_VarNode(self, node: VarNode, env: Environment):
        try:
            return env.get(node.name)
        except KeyError:
            raise _RuntimeException(RuntimeError_(
                f"Variable '{node.name}' no definida",
                node.line, node.column
            ))

    # ---------------------- EXPRESIONES ----------------------------- #

    def _eval_UnaryNode(self, node: UnaryNode, env: Environment):
        val = self._eval(node.operand, env)

        if node.op == "-":
            return -val

        if node.op == "not":
            return not val

        return val

    def _eval_BinOpNode(self, node: BinOpNode, env: Environment):
        # Lazy evaluation
        if node.op == "and":
            return bool(self._eval(node.left, env)) and bool(self._eval(node.right, env))

        if node.op == "or":
            return bool(self._eval(node.left, env)) or bool(self._eval(node.right, env))

        left  = self._eval(node.left, env)
        right = self._eval(node.right, env)

        try:
            if node.op == "+":   return left + right
            if node.op == "-":   return left - right
            if node.op == "*":   return left * right

            if node.op == "/":
                if right == 0:
                    raise _RuntimeException(RuntimeError_(
                        "División por cero", node.line, node.column))
                result = left / right
                return int(result) if (
                    result == int(result) and isinstance(left, int) and isinstance(right, int)
                ) else result

            if node.op == "%":
                if right == 0:
                    raise _RuntimeException(RuntimeError_(
                        "Módulo por cero", node.line, node.column))
                return left % right

            if node.op == "^":   return left ** right
            if node.op == "==":  return left == right
            if node.op == "!=":  return left != right
            if node.op == "<":   return left < right
            if node.op == ">":   return left > right
            if node.op == "<=":  return left <= right
            if node.op == ">=":  return left >= right

        except _RuntimeException:
            raise
        except Exception as e:
            raise _RuntimeException(RuntimeError_(
                f"Error en operación '{node.op}': {str(e)}",
                node.line, node.column
            ))

        return None

    # ---------------------- VARIABLES ----------------------------- #

    def _eval_AssignNode(self, node: AssignNode, env: Environment):
        value = self._eval(node.value, env)
        env.define(node.name, value)
        return None

    # ---------------------- FUNCIONES ----------------------------- #

    def _eval_FuncDefNode(self, node: FuncDefNode, env: Environment):
        self._functions[node.name] = node
        return None

    def _eval_FuncCallNode(self, node: FuncCallNode, env: Environment):

        # Built-in
        if node.name in BUILTIN_MATH:
            args = [self._eval(a, env) for a in node.args]
            try:
                return BUILTIN_MATH[node.name](*args)
            except Exception as e:
                raise _RuntimeException(RuntimeError_(
                    f"Argumento inválido para '{node.name}': {str(e)}",
                    node.line, node.column
                ))

        # Usuario
        if node.name not in self._functions:
            raise _RuntimeException(RuntimeError_(
                f"Función '{node.name}' no está definida",
                node.line, node.column
            ))

        func_def = self._functions[node.name]

        if len(node.args) != len(func_def.params):
            raise _RuntimeException(RuntimeError_(
                f"Función '{node.name}' espera {len(func_def.params)} argumento(s), "
                f"se pasaron {len(node.args)}",
                node.line, node.column
            ))

        func_env = Environment(parent=self.global_env)

        for param, arg_node in zip(func_def.params, node.args):
            func_env.define(param, self._eval(arg_node, env))

        try:
            self._eval(func_def.body, func_env)
        except _ReturnSignal as ret:
            return ret.value

        return None

    # ---------------------- CONTROL ----------------------------- #

    def _eval_BlockNode(self, node: BlockNode, env: Environment):
        for stmt in node.stmts:
            self._eval(stmt, env)

    def _eval_IfNode(self, node: IfNode, env: Environment):
        condition = self._eval(node.condition, env)

        if condition:
            self._eval(node.then_block, env)
        elif node.else_block:
            self._eval(node.else_block, env)

    def _eval_WhileNode(self, node: WhileNode, env: Environment):
        iterations = 0

        while self._eval(node.condition, env):
            self._eval(node.body, env)
            iterations += 1

            if iterations >= self._max_iterations:
                raise _RuntimeException(RuntimeError_(
                    f"Bucle while excedió el límite de {self._max_iterations} iteraciones",
                    node.line, node.column
                ))

    # ---------------------- OUTPUT ----------------------------- #

    def _eval_PrintNode(self, node: PrintNode, env: Environment):
        parts = []
        for arg in node.args:
            value = self._eval(arg, env)
    
            if isinstance(value, bool):
                formatted = "true" if value else "false"
            elif isinstance(value, float) and value == int(value):
                formatted = str(int(value))
            else:
                formatted = str(value)
    
            parts.append(formatted)
    
        self.output.append(" ".join(parts))
        return None

    # ---------------------- RETURN ----------------------------- #

    def _eval_ReturnNode(self, node: ReturnNode, env: Environment):
        value = self._eval(node.expr, env) if node.expr else None
        raise _ReturnSignal(value)