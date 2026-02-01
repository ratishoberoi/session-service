import httpx
from app.core.config import settings


async def send_feedback(payload: dict):
    
    async with httpx.AsyncClient(timeout=5) as client:
        try:
            await client.post(
                settings.FEEDBACK_URL,
                json=payload
            )
        except Exception as e:
            print("feedback failed:", e)
