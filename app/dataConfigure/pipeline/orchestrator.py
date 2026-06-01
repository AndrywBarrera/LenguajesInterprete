from app.dataConfigure.pipeline.result import MathLiteResult
from app.dataConfigure.pipeline.phases.lexical import run_lexical
from app.dataConfigure.pipeline.phases.syntactic import run_syntactic
from app.dataConfigure.pipeline.phases.semantic import run_semantic
from app.dataConfigure.pipeline.phases.execution import run_execution


def run_mathlite(source: str) -> MathLiteResult:
    result = MathLiteResult()

    # ── Léxico ─────────────────────────
    lex = run_lexical(source)
    result.tokens = lex["tokens"]
    result.add_errors(lex["errors"])

    # ── Sintáctico ─────────────────────
    syn = run_syntactic(lex["raw_tokens"])
    result.ast_text = syn["ast_text"]
    result.ast_json = syn["ast_json"]
    result.add_errors(syn["errors"])

    program = syn["program"]

    if not program or (syn["errors"] and not getattr(program, "stmts", [])):
        return result

    # ── Semántico ──────────────────────
    sem = run_semantic(program)
    result.add_errors(sem["errors"])

    if sem["errors"]:
        return result

    # ── Ejecución ──────────────────────
    exe = run_execution(program)
    result.output = exe["output"]
    result.add_errors(exe["errors"])

    result.success = len(result.errors) == 0
    return result