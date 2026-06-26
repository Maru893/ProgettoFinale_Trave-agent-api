import os

from dotenv import load_dotenv


load_dotenv()


class Settings:
    API_MODE = os.getenv("API_MODE", "prod").lower()
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY", "")
    MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o")

    FRONTEND_ORIGINS = [
        "http://127.0.0.1:8000",
        "http://localhost:8000",
    ]


settings = Settings()