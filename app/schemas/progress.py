from pydantic import BaseModel
from typing import Literal


class ProgressUpdate(BaseModel):
    session_id: str
    user_id: str
    current_step: int
    step_status: Literal["DONE", "ONGOING"]
