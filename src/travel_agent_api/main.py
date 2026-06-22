from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from travel_agent_api.config import settings
from travel_agent_api.routes import chat_router


app = FastAPI(
    title="Travel Agent API",
    description="API Python per un assistente di viaggio con FastAPI, LangChain e LangGraph",
    version="0.1.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    chat_router.router,
    tags=["Chat"],
    prefix="/chat",
)


@app.get("/")
def root():
    return {
        "message": "Travel Agent API attiva",
        "mode": settings.API_MODE,
        "docs": "http://127.0.0.1:8080/docs",
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "mode": settings.API_MODE,
    }