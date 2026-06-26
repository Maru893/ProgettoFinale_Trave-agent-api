from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from travel_agent_api.config import settings


@tool
def chain_historical_expert(input_text: str) -> str:
    """
    Risponde a domande storiche e culturali su una destinazione di viaggio.
    """

    print("*" * 80)
    print("chain_historical_expert")
    print("*" * 80)
    print("input_text:", input_text)

    model = ChatOpenAI(model_name=settings.MODEL_NAME)

    system_prompt = """
        Sei un esperto storico e culturale.
        Il tuo compito è fornire informazioni utili, chiare e accurate sulle destinazioni di viaggio.
        Rispondi in italiano.
        Usa un tono semplice, amichevole e professionale.
        Aggiungi emoji solo quando rendono la risposta più leggibile.
        """

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "{system_prompt}"),
            ("user", "{input_text}"),
        ]
    )

    chain = prompt | model

    result = chain.invoke(
        {
            "system_prompt": system_prompt,
            "input_text": input_text,
        }
    )

    return result.content