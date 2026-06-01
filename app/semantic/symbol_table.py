# ------------------------------------------------------------------ #
#  Tabla de símbolos
# ------------------------------------------------------------------ #

class SymbolTable:
    """
    Tabla de símbolos con soporte para alcances anidados.
    Cada nivel representa un alcance (global o función).
    """

    def __init__(self, parent: "SymbolTable | None" = None):
        self._table: dict[str, dict] = {}
        self.parent = parent

    def define(self, name: str, sym_type: str, kind: str = "var") -> bool:
        """Define un símbolo en el alcance actual. Retorna False si ya existe."""
        if name in self._table:
            return False
        self._table[name] = {"type": sym_type, "kind": kind}
        return True

    def lookup(self, name: str) -> dict | None:
        """Busca un símbolo en el alcance actual y en los padres."""
        if name in self._table:
            return self._table[name]
        if self.parent:
            return self.parent.lookup(name)
        return None

    def lookup_local(self, name: str) -> dict | None:
        """Busca solo en el alcance actual (sin subir)."""
        return self._table.get(name)