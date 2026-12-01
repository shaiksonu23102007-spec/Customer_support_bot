
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_upload import router as upload_router
from app.api.routes_chat import router as chat_router
from app.api.routes_summary import router as summary_router
from app.api.routes_auth import router as auth_router


app = FastAPI(
    title="AI Customer Support Bot",
    description="An AI-powered customer support knowledge assistant",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(upload_router)
app.include_router(chat_router)
app.include_router(summary_router)
app.include_router(auth_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Customer Support Bot!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }
