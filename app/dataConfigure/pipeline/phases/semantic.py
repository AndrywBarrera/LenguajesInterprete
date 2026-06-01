from app.semantic import SemanticAnalyzer


def run_semantic(program):
    analyzer = SemanticAnalyzer()
    analyzer.analyze(program)

    return {
        "errors": analyzer.errors
    }