from .expressions import *
from .statements import *

def ast_to_text(node: ASTNode, indent: int = 0) -> str:
    """Genera una representación en árbol de texto indentado del AST."""
    prefix = "  " * indent
    if node is None:
        return f"{prefix}(null)"

    name = type(node).__name__

    if isinstance(node, ProgramNode):
        lines = [f"{prefix}ProgramNode"]
        for s in node.stmts:
            lines.append(ast_to_text(s, indent + 1))
        return "\n".join(lines)

    if isinstance(node, NumberNode):
        return f"{prefix}NumberNode({node.value})"

    if isinstance(node, StringNode):
        return f'{prefix}StringNode("{node.value}")'

    if isinstance(node, BoolNode):
        return f"{prefix}BoolNode({node.value})"

    if isinstance(node, VarNode):
        return f"{prefix}VarNode({node.name})"

    if isinstance(node, UnaryNode):
        lines = [f"{prefix}UnaryNode({node.op})"]
        lines.append(ast_to_text(node.operand, indent + 1))
        return "\n".join(lines)

    if isinstance(node, BinOpNode):
        lines = [f"{prefix}BinOpNode({node.op})"]
        lines.append(ast_to_text(node.left,  indent + 1))
        lines.append(ast_to_text(node.right, indent + 1))
        return "\n".join(lines)

    if isinstance(node, AssignNode):
        lines = [f"{prefix}AssignNode(let {node.name} =)"]
        lines.append(ast_to_text(node.value, indent + 1))
        return "\n".join(lines)

    if isinstance(node, FuncDefNode):
        params = ", ".join(node.params)
        lines = [f"{prefix}FuncDefNode({node.name}({params}))"]
        lines.append(ast_to_text(node.body, indent + 1))
        return "\n".join(lines)

    if isinstance(node, FuncCallNode):
        lines = [f"{prefix}FuncCallNode({node.name})"]
        for a in node.args:
            lines.append(ast_to_text(a, indent + 1))
        return "\n".join(lines)

    if isinstance(node, BlockNode):
        lines = [f"{prefix}BlockNode"]
        for s in node.stmts:
            lines.append(ast_to_text(s, indent + 1))
        return "\n".join(lines)

    if isinstance(node, IfNode):
        lines = [f"{prefix}IfNode"]
        lines.append(f"{prefix}  [condition]")
        lines.append(ast_to_text(node.condition,  indent + 2))
        lines.append(f"{prefix}  [then]")
        lines.append(ast_to_text(node.then_block, indent + 2))
        if node.else_block:
            lines.append(f"{prefix}  [else]")
            lines.append(ast_to_text(node.else_block, indent + 2))
        return "\n".join(lines)

    if isinstance(node, WhileNode):
        lines = [f"{prefix}WhileNode"]
        lines.append(f"{prefix}  [condition]")
        lines.append(ast_to_text(node.condition, indent + 2))
        lines.append(f"{prefix}  [body]")
        lines.append(ast_to_text(node.body, indent + 2))
        return "\n".join(lines)

    if isinstance(node, PrintNode):
        lines = [f"{prefix}PrintNode"]
        for arg in node.args:
            lines.append(ast_to_text(arg, indent + 1))
        return "\n".join(lines)

    if isinstance(node, ReturnNode):
        lines = [f"{prefix}ReturnNode"]
        if node.expr:
            lines.append(ast_to_text(node.expr, indent + 1))
        return "\n".join(lines)

    return f"{prefix}{name}"
