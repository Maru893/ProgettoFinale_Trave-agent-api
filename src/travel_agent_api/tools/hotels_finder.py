import os
from typing import Optional

from dotenv import load_dotenv
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from serpapi import GoogleSearch


load_dotenv()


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

    api_mode = os.getenv("API_MODE", "test").lower()

    if api_mode == "test":
        return {
            "mode": "test",
            "message": "Ricerca hotel simulata.",
            "destination": params.q,
            "check_in_date": params.check_in_date,
            "check_out_date": params.check_out_date,
            "guests": {
                "adults": params.adults,
                "children": params.children,
            },
            "hotel_class": params.hotel_class,
            "hotels": [
                {
                    "name": "Hotel Demo Centro",
                    "stars": params.hotel_class,
                    "price_per_night": "€120",
                    "rating": 4.5,
                    "description": "Hotel centrale vicino alle principali attrazioni.",
                },
                {
                    "name": "Travel Comfort Hotel",
                    "stars": params.hotel_class,
                    "price_per_night": "€95",
                    "rating": 4.2,
                    "description": "Soluzione comoda per viaggi culturali e soggiorni brevi.",
                },
            ],
        }

    serpapi_key = os.getenv("SERPAPI_API_KEY")

    if not serpapi_key:
        return "SERPAPI_API_KEY non configurata nel file .env."

    try:
        search_params = {
            "api_key": serpapi_key,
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

        return results.get("properties", results)

    except Exception as error:
        return str(error)