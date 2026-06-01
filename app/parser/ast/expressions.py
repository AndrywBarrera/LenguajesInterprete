from dataclasses import dataclass, field
from typing import Any
from .base import ASTNode


@dataclass
class NumberNode(ASTNode):
    value: Any = 0

    def to_dict(self):
        return {"node": "NumberNode", "value": self.value,
                "line": self.line, "col": self.column}


@dataclass
class StringNode(ASTNode):
    value: str = ""

    def to_dict(self):
        return {"node": "StringNode", "value": self.value,
                "line": self.line, "col": self.column}


@dataclass
class BoolNode(ASTNode):
    value: bool = False

    def to_dict(self):
        return {"node": "BoolNode", "value": self.value,
                "line": self.line, "col": self.column}


@dataclass
class VarNode(ASTNode):
    name: str = ""

    def to_dict(self):
        return {"node": "VarNode", "name": self.name,
                "line": self.line, "col": self.column}


@dataclass
class UnaryNode(ASTNode):
    op: str = ""
    operand: ASTNode = None

    def to_dict(self):
        return {"node": "UnaryNode", "op": self.op,
                "operand": self.operand.to_dict() if self.operand else None,
                "line": self.line, "col": self.column}


@dataclass
class BinOpNode(ASTNode):
    op: str = ""
    left: ASTNode = None
    right: ASTNode = None
    inferred_type: str = ""

    def to_dict(self):
        return {
            "node":  "BinOpNode",
            "op":    self.op,
            "left":  self.left.to_dict() if self.left else None,
            "right": self.right.to_dict() if self.right else None,
            "line":  self.line, "col": self.column,
        }


@dataclass
class FuncCallNode(ASTNode):
    name: str = ""
    args: list[ASTNode] = field(default_factory=list)
    inferred_type: str = ""

    def to_dict(self):
        return {
            "node": "FuncCallNode",
            "name": self.name,
            "args": [a.to_dict() for a in self.args],
            "line": self.line, "col": self.column,
        }