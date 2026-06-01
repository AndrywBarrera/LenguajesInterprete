from app.dataConfigure.pipeline.phases.lexical import run_lexical
from app.dataConfigure.pipeline.phases.syntactic import run_syntactic
from app.dataConfigure.pipeline.phases.semantic import run_semantic


def run_repl_line(source: str, interpreter) -> dict:
    errors = []

    # Léxico
    lex = run_lexical(source)
    errors += lex["errors"]

    # Sintáctico
    syn = run_syntactic(lex["raw_tokens"])
    errors += syn["errors"]

    program = syn["program"]

    if errors or not program:
        return {"output": "", "errors": errors}

    # Semántico
    sem = run_semantic(program)
    errors += sem["errors"]

    # Ejecución incremental
    output_parts = []
    for stmt in program.stmts:
        result = interpreter.run_line(stmt)
        if result:
            output_parts.append(result)

    errors += interpreter.errors
    interpreter.errors.clear()

    output_str = "\n".join(output_parts + interpreter.output)
    interpreter.output.clear()

    return {"output": output_str, "errors": errors}