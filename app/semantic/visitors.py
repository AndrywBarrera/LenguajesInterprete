from ..parser.ast import *
from .types import *
from .types import BUILTIN_RETURN_TYPES
from .errors import SemanticError

def _generic_visit(self, node: ASTNode) -> str:
    return VOID

def _visit_ProgramNode(self, node: ProgramNode) -> str:
    for stmt in node.stmts:
        self._visit(stmt)
    return VOID

def _visit_NumberNode(self, node: NumberNode) -> str:
    return INT if isinstance(node.value, int) else REAL

def _visit_StringNode(self, node: StringNode) -> str:
    return STRING

def _visit_BoolNode(self, node: BoolNode) -> str:
    return BOOL

def _visit_VarNode(self, node: VarNode) -> str:
    sym = self._current_scope.lookup(node.name)
    if sym is None:
        self._error("SE-01",
            f"Variable '{node.name}' no declarada antes de su uso", node)
        return ANY
    return sym["type"]

def _visit_UnaryNode(self, node: UnaryNode) -> str:
    operand_type = self._visit(node.operand)
    if node.op == "-":
        if operand_type not in NUMERIC_TYPES and operand_type != ANY:
            self._error("SE-05",
                f"Operador unario '-' no es válido para tipo {operand_type}", node)
        return operand_type
    if node.op == "not":
        if operand_type != BOOL and operand_type != ANY:
            self._error("SE-05",
                f"Operador 'not' requiere tipo Bool, se recibió {operand_type}", node)
        return BOOL
    return ANY

def _visit_BinOpNode(self, node: BinOpNode) -> str:
    left_type  = self._visit(node.left)
    right_type = self._visit(node.right)

    if node.op in ARITH_OPS:
        if left_type == STRING or right_type == STRING:
            self._error("SE-05",
                f"Operación '{node.op}' no permitida entre {left_type} y {right_type}",
                node)
            return ANY
        if left_type == BOOL or right_type == BOOL:
            self._error("SE-05",
                f"Operación '{node.op}' no permitida con tipo Bool", node)
            return ANY
        if REAL in (left_type, right_type):
            return REAL
        return INT

    if node.op in COMPARE_OPS:
        return BOOL

    if node.op in LOGICAL_OPS:
        return BOOL

    return ANY

def _visit_AssignNode(self, node: AssignNode) -> str:
    val_type = self._visit(node.value)

    if self._current_scope.lookup_local(node.name):
        sym = self._current_scope.lookup_local(node.name)
        sym["type"] = val_type
    else:
        self._current_scope.define(node.name, val_type)
    return VOID

def _visit_FuncDefNode(self, node: FuncDefNode) -> str:
    prev_in_function = self._in_function
    self._in_function = True
    self._push_scope()

    for param in node.params:
        self._current_scope.define(param, ANY, "param")

    self._visit(node.body)
    self._pop_scope()
    self._in_function = prev_in_function
    return VOID

def _visit_FuncCallNode(self, node: FuncCallNode) -> str:
    if node.name in BUILTIN_RETURN_TYPES:
        for arg in node.args:
            self._visit(arg)
        return BUILTIN_RETURN_TYPES[node.name]

    if node.name not in self._functions:
        self._error("SE-03",
            f"Función '{node.name}' no está definida en el programa", node)
        for arg in node.args:
            self._visit(arg)
        return ANY

    func_info = self._functions[node.name]
    expected_arity = len(func_info["params"])
    actual_arity   = len(node.args)

    if expected_arity != actual_arity:
        self._error("SE-04",
            f"Función '{node.name}' espera {expected_arity} argumento(s), "
            f"se pasaron {actual_arity}",
            node)

    for arg in node.args:
        self._visit(arg)

    return func_info.get("return_type", ANY)

def _visit_BlockNode(self, node: BlockNode) -> str:
    for stmt in node.stmts:
        self._visit(stmt)
    return VOID

def _visit_IfNode(self, node: IfNode) -> str:
    cond_type = self._visit(node.condition)
    if cond_type not in (BOOL, ANY):
        self._error("SE-05",
            f"La condición del 'if' debe ser de tipo Bool, se recibió {cond_type}",
            node)
    self._visit(node.then_block)
    if node.else_block:
        self._visit(node.else_block)
    return VOID

def _visit_WhileNode(self, node: WhileNode) -> str:
    cond_type = self._visit(node.condition)
    if cond_type not in (BOOL, ANY):
        self._error("SE-05",
            f"La condición del 'while' debe ser de tipo Bool, se recibió {cond_type}",
            node)
    self._visit(node.body)
    return VOID

def _visit_PrintNode(self, node: PrintNode) -> str:
    for arg in node.args:
        self._visit(arg)
    return VOID

def _visit_ReturnNode(self, node: ReturnNode) -> str:
    if not self._in_function:
        self._error("SE-06",
            "Uso de 'return' fuera del cuerpo de una función", node)
    if node.expr:
        return self._visit(node.expr)
    return VOID