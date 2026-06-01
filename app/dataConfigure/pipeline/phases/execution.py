from app.interpreter import Interpreter


def run_execution(program):
    interpreter = Interpreter()
    interpreter.run(program)

    return {
        "output": interpreter.output,
        "errors": interpreter.errors
    }