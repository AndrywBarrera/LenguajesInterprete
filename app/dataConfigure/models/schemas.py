from pydantic import BaseModel
from typing import Optional

class RunRequest(BaseModel):
    source: str


class ReplRequest(BaseModel):
    session_id: Optional[str] = None
    line: str


class SaveTestRequest(BaseModel):
    name:        str
    description: Optional[str] = ""
    source:      str
    category:    Optional[str] = "general"