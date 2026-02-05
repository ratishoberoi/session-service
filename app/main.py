from fastapi import FastAPI
from app.api.session_routes import router as session_router
from app.api.manual_routes import router as manual_router
from app.api.progress_routes import router as progress_router
from app.api.message_routes import router as message_router
from app.api.session_query_routes import router as session_query_router
from app.db.base import Base
from app.db.session import engine
import app.db.model_registry

app = FastAPI(title="Session Service")
app.include_router(session_router)
app.include_router(manual_router)
app.include_router(progress_router)
app.include_router(message_router)
app.include_router(session_query_router)
@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)
@app.get("/")
def health():
    return {"status": "ok"}