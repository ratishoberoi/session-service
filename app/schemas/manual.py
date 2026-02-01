from pydantic import BaseModel


class ManualCreate(BaseModel):
    manual_id: str
    title: str
    total_steps: int
    extra_data: dict | None = None


class ManualResponse(BaseModel):
    manual_id: str
    title: str
    total_steps: int
    extra_data: dict | None

    class Config:
        from_attributes = True
