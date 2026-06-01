import uuid
from app.interpreter.interpreter import Interpreter

_repl_sessions: dict[str, Interpreter] = {}


def get_or_create_session(session_id: str | None):
    sid = session_id or str(uuid.uuid4())

    if sid not in _repl_sessions:
        _repl_sessions[sid] = Interpreter()

    return sid, _repl_sessions[sid]


def delete_session(session_id: str):
    _repl_sessions.pop(session_id, None)