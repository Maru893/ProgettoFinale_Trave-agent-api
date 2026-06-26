from typing import Optional

from langchain_core.tools import tool
from pydantic import BaseModel, Field
from serpapi import GoogleSearch

from travel_agent_api.config import settings


class HotelsInput(BaseModel):
    q: str = Field(description="Destinazione o città dove cercare l'hotel.")
    check_in_date: str = Field(description="Data di check-in nel formato YYYY-MM-DD.")
    check_out_date: str = Field(description="Data di check-out nel formato YYYY-MM-DD.")
    adults: Optional[int] = Field(1, description="Numero di adulti.")
    children: Optional[int] = Field(0, description="Numero di bambini.")
    hotel_class: Optional[int] = Field(3, ge=2, le=5, description="Classe hotel da 2 a 5 stelle.")


class HotelsInputSchema(BaseModel):
    params: HotelsInput


@tool(args_schema=HotelsInputSchema)
def hotels_finder(params: HotelsInput) -> dict | list | str:
    """
    Cerca hotel usando SerpApi Google Hotels.
    """

    print("*" * 80)
    print("hotels_finder")
    print("*" * 80)
    print("params:", params)

    if not settings.SERPAPI_API_KEY:
        return "SERPAPI_API_KEY non configurata nel file .env."

    try:
        search_params = {
            "api_key": settings.SERPAPI_API_KEY,
            "engine": "google_hotels",
            "hl": "it",
            "gl": "it",
            "currency": "EUR",
            "q": params.q,
            "check_in_date": params.check_in_date,
            "check_out_date": params.check_out_date,
            "adults": params.adults,
            "children": params.children,
            "hotel_class": params.hotel_class,
            "num": 5,
        }

        search = GoogleSearch(search_params)
        results = search.get_dict()


        print("SerpApi hotels result:", results)
        return results.get("properties", results)

    except Exception as error:
        return str(error)
