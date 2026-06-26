from typing import Optional

from langchain_core.tools import tool
from pydantic import BaseModel, Field
from serpapi import GoogleSearch

from travel_agent_api.config import settings


class FlightsInput(BaseModel):
    departure_airport: str = Field(description="Codice IATA dell'aeroporto di partenza.")
    arrival_airport: str = Field(description="Codice IATA dell'aeroporto di arrivo.")
    outbound_date: str = Field(description="Data di partenza nel formato YYYY-MM-DD.")
    return_date: str = Field(description="Data di ritorno nel formato YYYY-MM-DD.")
    adults: Optional[int] = Field(1, description="Numero di adulti.")
    children: Optional[int] = Field(0, description="Numero di bambini.")


class FlightsInputSchema(BaseModel):
    params: FlightsInput


@tool(args_schema=FlightsInputSchema)
def flights_finder(params: FlightsInput) -> dict | str:
    """
    Cerca voli usando SerpApi Google Flights.
    """

    print("*" * 80)
    print("flights_finder")
    print("*" * 80)
    print("params:", params)

    if not settings.SERPAPI_API_KEY:
        return "SERPAPI_API_KEY non configurata nel file .env."

    try:
        search_params = {
            "api_key": settings.SERPAPI_API_KEY,
            "engine": "google_flights",
            "hl": "it",
            "gl": "it",
            "currency": "EUR",
            "stops": "1",
            "departure_id": params.departure_airport,
            "arrival_id": params.arrival_airport,
            "outbound_date": params.outbound_date,
            "return_date": params.return_date,
            "adults": params.adults,
            "children": params.children,
        }

        search = GoogleSearch(search_params)
        return search.get_dict()

        print("SerAPI flights result", results)
        return results

    except Exception as error:
        return str(error)
