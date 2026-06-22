from fastapi import APIRouter
from pydantic import BaseModel


router = APIRouter()


class ChatCompletionRequest(BaseModel):
    messages: list

    model_config = {
        "json_schema_extra": {
            "example": {
                "messages": [
                    {
                        "role": "user",
                        "content": "Vorrei organizzare un viaggio a Roma",
                    }
                ]
            }
        }
    }


@router.post("/travel-agent")
def chat_completion(request: ChatCompletionRequest):
    print("*" * 80)
    print("chat_completion")
    print("*" * 80)
    print("Messaggi ricevuti:", request.messages)

    return [
        *request.messages,
        {
            "type": "ai",
            "role": "assistant",
            "content": "Risposta di test: il router FastAPI funziona correttamente.",
        },
    ]