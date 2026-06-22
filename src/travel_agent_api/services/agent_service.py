import os
from datetime import datetime

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from travel_agent_api.tools.chain_historical_expert import chain_historical_expert
from travel_agent_api.tools.chain_travel_plan import chain_travel_plan
from travel_agent_api.tools.flights_finder import flights_finder
from travel_agent_api.tools.hotels_finder import hotels_finder
from travel_agent_api.config import settings


load_dotenv()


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
        self.api_mode = settings.API_MODE

        self.tools = [
            chain_historical_expert,
            flights_finder,
            hotels_finder,
            chain_travel_plan,
        ]

        self.agent_executor = None

        if self.api_mode == "prod":
            self.model = ChatOpenAI(model_name=settings.MODEL_NAME)
            self.agent_executor = create_react_agent(self.model, self.tools)
        else:
            self.model = None

    def run(self, messages: list):
        print("*" * 80)
        print("Agent.run")
        print("*" * 80)
        print("api_mode:", self.api_mode)
        print("messages:", messages)

        if self.api_mode == "test":
            return self.run_test_mode(messages)

        system_prompt = f"""
            Sei un travel planner.
            Il tuo compito è aiutare l'utente a organizzare viaggi.

            La data di oggi è {self.current_datetime}.

            Puoi usare questi tool:
            - chain_historical_expert per informazioni storiche e culturali
            - flights_finder per cercare voli
            - hotels_finder per cercare hotel
            - chain_travel_plan per creare itinerari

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
            *messages,
        ]

        response = self.agent_executor.invoke(
            {
                "messages": conversation_history,
            }
        )

        return response["messages"][1:]

    def run_test_mode(self, messages: list):
        last_message = self.get_last_user_message(messages)
        content = last_message.lower()

        if "volo" in content or "voli" in content:
            assistant_message = {
                "type": "ai",
                "role": "assistant",
                "content": (
                    "✈️ Modalità test: ho riconosciuto una richiesta sui voli. "
                    "In produzione userei il tool flights_finder per cercare voli reali."
                ),
            }
        elif "hotel" in content or "albergo" in content:
            assistant_message = {
                "type": "ai",
                "role": "assistant",
                "content": (
                    "🏨 Modalità test: ho riconosciuto una richiesta sugli hotel. "
                    "In produzione userei il tool hotels_finder per cercare strutture reali."
                ),
            }
        elif "storia" in content or "storico" in content or "cultura" in content:
            assistant_message = {
                "type": "ai",
                "role": "assistant",
                "content": (
                    "🏛️ Modalità test: ho riconosciuto una richiesta storica o culturale. "
                    "In produzione userei il tool chain_historical_expert."
                ),
            }
        elif "itinerario" in content or "piano" in content or "organizzare" in content or "viaggio" in content:
            assistant_message = {
                "type": "ai",
                "role": "assistant",
                "content": (
                    "🗺️ Modalità test: ho riconosciuto una richiesta di pianificazione viaggio. "
                    "In produzione userei il tool chain_travel_plan per creare un itinerario."
                ),
            }
        else:
            assistant_message = {
                "type": "ai",
                "role": "assistant",
                "content": (
                    "Ciao! Sono il Travel Agent in modalità test. "
                    "Posso aiutarti con voli, hotel, itinerari e informazioni culturali."
                ),
            }

        return [
            *messages,
            assistant_message,
        ]

    def get_last_user_message(self, messages: list) -> str:
        if not messages:
            return ""

        for message in reversed(messages):
            role = message.get("role") or message.get("type")

            if role in ["user", "human"]:
                return message.get("content", "")

        return ""