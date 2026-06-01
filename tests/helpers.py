def errors_by_phase(errors, phase):
    return [e for e in errors if e["phase"] == phase]