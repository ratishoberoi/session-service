from pydantic import BaseModel


class NextStepResponse(BaseModel):
    session_id: str
    current_step: int
    next_step: int | None
    completed: bool
