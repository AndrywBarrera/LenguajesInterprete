from dataclasses import dataclass, field
from typing import Optional
from .base import ASTNode
from .expressions import *


@dataclass
class AssignNode(ASTNode):
    name: str = ""
    value: ASTNode = None

    def to_dict(self):
        return {
            "node": "AssignNode",
            "name": self.name,
            "value": self.value.to_dict() if self.value else None,
            "line": self.line, "col": self.column,
        }


@dataclass
class BlockNode(ASTNode):
    stmts: list[ASTNode] = field(default_factory=list)

    def to_dict(self):
        return {
            "node": "BlockNode",
            "stmts": [s.to_dict() for s in self.stmts],
            "line": self.line, "col": self.column,
        }


@dataclass
class FuncDefNode(ASTNode):
    name: str = ""
    params: list[str] = field(default_factory=list)
    body: BlockNode = None

    def to_dict(self):
        return {
            "node": "FuncDefNode",
            "name": self.name,
            "params": self.params,
            "body": self.body.to_dict() if self.body else None,
            "line": self.line, "col": self.column,
        }


@dataclass
class IfNode(ASTNode):
    condition: ASTNode = None
    then_block: BlockNode = None
    else_block: Optional[BlockNode] = None

    def to_dict(self):
        return {
            "node": "IfNode",
            "condition": self.condition.to_dict() if self.condition else None,
            "then_block": self.then_block.to_dict() if self.then_block else None,
            "else_block": self.else_block.to_dict() if self.else_block else None,
            "line": self.line, "col": self.column,
        }


@dataclass
class WhileNode(ASTNode):
    condition: ASTNode = None
    body: BlockNode = None

    def to_dict(self):
        return {
            "node": "WhileNode",
            "condition": self.condition.to_dict() if self.condition else None,
            "body": self.body.to_dict() if self.body else None,
            "line": self.line, "col": self.column,
        }


@dataclass
class PrintNode(ASTNode):
    args: list = None  

    def to_dict(self):
        return {
            "node": "PrintNode",
            "args": [arg.to_dict() for arg in self.args] if self.args else [],
            "line": self.line,
            "col": self.column,
        }


@dataclass
class ReturnNode(ASTNode):
    expr: ASTNode = None

    def to_dict(self):
        return {
            "node": "ReturnNode",
            "expr": self.expr.to_dict() if self.expr else None,
            "line": self.line, "col": self.column,
        }


@dataclass
class ProgramNode(ASTNode):
    stmts: list[ASTNode] = field(default_factory=list)

    def to_dict(self):
        return {
            "node": "ProgramNode",
            "stmts": [s.to_dict() for s in self.stmts],
        }