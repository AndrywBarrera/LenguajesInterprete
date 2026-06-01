from ..parser.ast import *
from .symbol_table import SymbolTable
from .errors import SemanticError
from .types import *
from . import visitors


class SemanticAnalyzer:

    def __init__(self):
        self.errors:  list[SemanticError] = []
        self.global_scope = SymbolTable()
        self._scope_stack: list[SymbolTable] = [self.global_scope]
        self._in_function = False
        self._functions: dict[str, dict] = {}

    @property
    def _current_scope(self) -> SymbolTable:
        return self._scope_stack[-1]

    def _push_scope(self):
        new_scope = SymbolTable(parent=self._current_scope)
        self._scope_stack.append(new_scope)
        return new_scope

    def _pop_scope(self):
        if len(self._scope_stack) > 1:
            self._scope_stack.pop()

    def _error(self, code: str, message: str, node: ASTNode):
        self.errors.append(SemanticError(code, message, node.line, node.column))

    def analyze(self, program: ProgramNode) -> str:
        for stmt in program.stmts:
            if isinstance(stmt, FuncDefNode):
                self._register_function(stmt)

        last_type = VOID
        for stmt in program.stmts:
            last_type = self._visit(stmt)
        return last_type

    def _register_function(self, node: FuncDefNode):
        if node.name in self._functions:
            self._error("SE-02",
                f"Redeclaración de función '{node.name}'", node)
            return
        self._functions[node.name] = {
            "params": node.params,
            "return_type": ANY,
        }

    def _visit(self, node: ASTNode) -> str:
        if node is None:
            return VOID
    
        method = getattr(visitors, f"_visit_{type(node).__name__}", None)
    
        if method is None:
            result = visitors._generic_visit(self, node)
        else:
            result = method(self, node)
    
        if hasattr(node, "inferred_type"):
            node.inferred_type = result
    
        return result