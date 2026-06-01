from dataclasses import dataclass

@dataclass
class ASTNode:
    line:   int = 0
    column: int = 0

    def accept(self, visitor):
        method_name = f"visit_{type(self).__name__}"
        method = getattr(visitor, method_name, visitor.generic_visit)
        return method(self)

    def to_dict(self) -> dict:
        raise NotImplementedError