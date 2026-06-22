import os
from typing import Optional

from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


load_dotenv()


class TravelPlanInput(BaseModel):
    start_date: str = Field(description="Data di inizio del viaggio nel formato YYYY-MM-DD.")
    end_date: str = Field(description="Data di fine del viaggio nel formato YYYY-MM-DD.")
    destination: str = Field(description="Destinazione del viaggio.")
    adults: Optional[int] = Field(1, description="Numero di adulti.")
    children: Optional[int] = Field(0, description="Numero di bambini.")
    travel_style: str = Field(description="Stile del viaggio, per esempio cultura, relax, avventura, lusso o famiglia.")
    budget: Optional[int] = Field(None, description="Budget totale del viaggio.")
    activities: str = Field(description="Attività preferite.")
    food_restriction: str = Field(description="Restrizioni alimentari.")


class TravelPlanInputSchema(BaseModel):
    params: TravelPlanInput


class TravelDayOutput(BaseModel):
    day: str
    morning: str
    afternoon: str
    evening: str


class TravelPlanOutput(BaseModel):
    travel_plan: list[TravelDayOutput]


@tool(args_schema=TravelPlanInputSchema)
def chain_travel_plan(params: TravelPlanInput) -> dict:
    """
    Genera un piano di viaggio personalizzato.
    """

    print("*" * 80)
    print("chain_travel_plan")
    print("*" * 80)
    print("params:", params)

    api_mode = os.getenv("API_MODE", "test").lower()

    if api_mode == "test":
        return {
            "travel_plan": [
                {
                    "day": params.start_date,
                    "morning": f"Arrivo a {params.destination} e prima passeggiata orientativa nel centro.",
                    "afternoon": f"Visita alle attrazioni principali legate a: {params.activities}.",
                    "evening": "Cena in un ristorante locale rispettando le restrizioni alimentari indicate.",
                },
                {
                    "day": params.end_date,
                    "morning": "Visita libera e attività leggere.",
                    "afternoon": "Ultimi acquisti o passeggiata in zona centrale.",
                    "evening": "Rientro o conclusione del viaggio.",
                },
            ]
        }

    model = ChatOpenAI(model_name="gpt-4o")
    output_parser = PydanticOutputParser(pydantic_object=TravelPlanOutput)

    system_prompt = f"""
Sei un esperto di viaggi.
Crea un piano viaggio chiaro, utile e realistico.

Dati del viaggio:
- Data inizio: {params.start_date}
- Data fine: {params.end_date}
- Destinazione: {params.destination}
- Adulti: {params.adults}
- Bambini: {params.children}
- Stile viaggio: {params.travel_style}
- Budget totale: {params.budget}
- Attività preferite: {params.activities}
- Restrizioni alimentari: {params.food_restriction}

Rispondi in italiano.
Dividi ogni giornata in mattina, pomeriggio e sera.
Usa un tono semplice e utile.
"""

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("human", "Crea il piano viaggio seguendo questo formato:\n{format_instructions}"),
        ]
    )

    chain = prompt | model | output_parser

    result = chain.invoke(
        {
            "format_instructions": output_parser.get_format_instructions(),
        }
    )

    return result.model_dump()