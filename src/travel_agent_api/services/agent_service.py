from datetime import datetime

from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from travel_agent_api.config import settings
from travel_agent_api.tools.chain_historical_expert import chain_historical_expert
from travel_agent_api.tools.chain_travel_plan import chain_travel_plan
from travel_agent_api.tools.flights_finder import flights_finder
from travel_agent_api.tools.hotels_finder import hotels_finder


FLIGHTS_OUTPUT = """
Formato voli:
## Miglior opzione
### Andata
- Compagnia aerea
- Data di partenza
- Ora di partenza
- Durata del volo
- Prezzo

### Ritorno
- Compagnia aerea
- Data di ritorno
- Ora di ritorno
- Durata del volo
- Prezzo
"""


HOTELS_OUTPUT = """
Formato hotel:
#### Hotel 1
- Nome hotel
- Descrizione
- Prezzo per notte
- Valutazione
- Servizi inclusi
"""


TRAVEL_PLAN_OUTPUT = """
Formato itinerario:
### Giorno 1
- Mattina
- Pomeriggio
- Sera
"""


class Agent:
    def __init__(self):
        print("*" * 80)
        print("Agent.__init__")
        print("*" * 80)

        self.current_datetime = datetime.now()

        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY non configurata nel file .env")

        self.model = ChatOpenAI(model_name=settings.MODEL_NAME)
        self.tools = [
            chain_historical_expert,
            flights_finder,
            hotels_finder,
            chain_travel_plan,
        ]
        self.agent_executor = create_react_agent(self.model, self.tools)

    def run(self, messages: list):
        print("*" * 80)
        print("Agent.run")
        print("*" * 80)
        print("messages:", messages)

        system_prompt = f"""
Sei un travel planner.
Il tuo compito è aiutare l'utente a organizzare viaggi.

La data di oggi è {self.current_datetime}.

Puoi usare questi tool:
- chain_historical_expert per informazioni storiche e culturali
- flights_finder per cercare voli
- hotels_finder per cercare hotel
- chain_travel_plan per creare itinerari

Quando l'utente chiede voli, usa flights_finder.
Quando l'utente chiede hotel, usa hotels_finder.
Quando l'utente chiede un itinerario, usa chain_travel_plan.
Quando l'utente chiede informazioni storiche o culturali, usa chain_historical_expert.

Rispondi in italiano.
Usa un tono chiaro, utile e amichevole.
Aggiungi emoji solo quando migliorano la leggibilità.

Usa questi formati come riferimento.

{FLIGHTS_OUTPUT}

{HOTELS_OUTPUT}

{TRAVEL_PLAN_OUTPUT}
"""

        conversation_history = [
            {
                "role": "system",
                "content": system_prompt,
            },
            *self.normalize_messages(messages),
        ]

        response = self.agent_executor.invoke(
            {
                "messages": conversation_history,
            }
        )

        return self.serialize_messages(response["messages"])

    def normalize_messages(self, messages: list) -> list:
        normalized_messages = []

        for message in messages:
            role = message.get("role") or message.get("type")
            content = message.get("content", "")

            if role == "human":
                role = "user"

            if role == "ai":
                role = "assistant"

            if role in ["user", "assistant"]:
                normalized_messages.append(
                    {
                        "role": role,
                        "content": content,
                    }
                )

        return normalized_messages

    def serialize_messages(self, messages: list) -> list:
        serialized_messages = []

        for message in messages:
            message_type = getattr(message, "type", None)
            content = getattr(message, "content", "")

            if message_type == "system":
                continue

            if message_type == "human":
                serialized_messages.append(
                    {
                        "type": "human",
                        "role": "user",
                        "content": content,
                    }
                )

            if message_type == "ai" and content:
                serialized_messages.append(
                    {
                        "type": "ai",
                        "role": "assistant",
                        "content": content,
                    }
                )

        return serialized_messages