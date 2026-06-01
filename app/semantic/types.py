# ------------------------------------------------------------------ #
#  Tipos del sistema
# ------------------------------------------------------------------ #

INT    = "Int"
REAL   = "Real"
BOOL   = "Bool"
STRING = "String"
VOID   = "Void"
ANY    = "Any"   # tipo comodín para funciones integradas

NUMERIC_TYPES = {INT, REAL}
ARITH_OPS     = {"+", "-", "*", "/", "%", "^"}
COMPARE_OPS   = {"==", "!=", "<", ">", "<=", ">="}
LOGICAL_OPS   = {"and", "or", "not"}

BUILTIN_RETURN_TYPES = {
    "sin": REAL, "cos": REAL, "tan": REAL,
    "sqrt": REAL, "log": REAL, "abs": ANY,
    "floor": INT, "ceil": INT,
}