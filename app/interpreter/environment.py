class Environment:
    def __init__(self, parent: "Environment | None" = None):
        self._vars: dict = {}
        self.parent = parent

    def get(self, name: str):
        if name in self._vars:
            return self._vars[name]
        if self.parent:
            return self.parent.get(name)
        raise KeyError(name)

    def set(self, name: str, value):
        if name in self._vars:
            self._vars[name] = value
            return
        if self.parent and self.parent.has(name):
            self.parent.set(name, value)
            return
        self._vars[name] = value

    def has(self, name: str) -> bool:
        if name in self._vars:
            return True
        if self.parent:
            return self.parent.has(name)
        return False

    def define(self, name: str, value):
        self._vars[name] = value