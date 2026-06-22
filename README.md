# Travel Agent API

Travel Agent API è il progetto finale della specializzazione **Agentic AI & Python**.

Il progetto consiste in una API sviluppata con **Python**, **FastAPI**, **LangChain**, **LangGraph** e **OpenAI**.

L'obiettivo è creare un assistente di viaggio intelligente capace di aiutare l'utente a:

* cercare voli
* cercare hotel
* creare itinerari di viaggio
* ricevere informazioni storiche e culturali sulle destinazioni
* interagire con un client web Laravel

Il progetto Python rappresenta la parte principale da consegnare.

---

## Tecnologie usate

* Python
* Poetry
* FastAPI
* Uvicorn
* Pydantic
* LangChain
* LangGraph
* OpenAI
* SerpApi
* python-dotenv

---

## Struttura del progetto

```text
travel-agent-api/
├── README.md
├── pyproject.toml
├── poetry.lock
├── .env.example
├── .gitignore
├── src/
│   └── travel_agent_api/
│       ├── __init__.py
│       ├── config.py
│       ├── main.py
│       ├── routes/
│       │   ├── __init__.py
│       │   └── chat_router.py
│       ├── services/
│       │   ├── __init__.py
│       │   └── agent_service.py
│       └── tools/
│           ├── __init__.py
│           ├── chain_historical_expert.py
│           ├── chain_travel_plan.py
│           ├── flights_finder.py
│           └── hotels_finder.py
└── tests/
    └── __init__.py
```

---

## Funzionamento generale

Il flusso dell'applicazione è questo:

```text
utente
↓
client Laravel oppure Swagger UI
↓
POST /chat/travel-agent
↓
chat_router.py
↓
Agent.run()
↓
tool LangChain / LangGraph
↓
risposta finale
```

L'endpoint principale dell'API è:

```text
POST /chat/travel-agent
```

L'API Python gira sulla porta:

```text
http://127.0.0.1:8080
```

Il client Laravel gira sulla porta:

```text
http://localhost:8000
```

---

## Installazione

Creare il progetto con Poetry:

```bash
poetry new travel-agent-api
cd travel-agent-api
```

Impostare Python 3.12:

```bash
poetry env use python3.12
```

Installare le dipendenze:

```bash
poetry add fastapi uvicorn openai langchain-openai langchain-community langgraph pydantic python-dotenv google-search-results
```

Installare il progetto locale:

```bash
poetry install
```

Verificare le dipendenze:

```bash
poetry run python -c "import fastapi, uvicorn, openai, langgraph, dotenv; print('Dipendenze Travel Agent ok')"
```

---

## Variabili d'ambiente

Il progetto usa un file `.env` per gestire le chiavi e la modalità di esecuzione.

Il file `.env` non deve essere caricato su GitHub.

Il file pubblico è `.env.example`:

```env
OPENAI_API_KEY=""
SERPAPI_API_KEY=""
API_MODE="test"
MODEL_NAME="gpt-4o"
```

Significato delle variabili:

```text
OPENAI_API_KEY      chiave API OpenAI
SERPAPI_API_KEY     chiave SerpApi per voli e hotel
API_MODE            modalità test o prod
MODEL_NAME          modello OpenAI da usare
```

Per creare il file `.env`:

```bash
cp .env.example .env
```

Poi inserire le chiavi vere se si vuole usare la modalità produzione.

---

## Modalità test e modalità produzione

Ho aggiunto una personalizzazione importante:

```text
API_MODE="test"
API_MODE="prod"
```

### Modalità test

In modalità test, il progetto non chiama OpenAI e non chiama SerpApi.

I tool restituiscono risposte simulate.

Questa modalità è utile per:

* testare l'API senza consumare crediti
* verificare il collegamento con Laravel
* controllare il tracing nel terminale
* lavorare in sicurezza durante lo sviluppo

### Modalità produzione

In modalità produzione, l'Agent usa:

* OpenAI tramite LangChain
* LangGraph con `create_react_agent`
* SerpApi per voli e hotel

Per usare la modalità produzione bisogna configurare il file `.env`:

```env
OPENAI_API_KEY="la_tua_chiave_openai"
SERPAPI_API_KEY="la_tua_chiave_serpapi"
API_MODE="prod"
MODEL_NAME="gpt-4o"
```

---

## File principali

### `config.py`

Questo file centralizza la configurazione del progetto.

Contiene:

* modalità API
* chiave OpenAI
* chiave SerpApi
* nome del modello
* origini frontend per CORS

Ho creato questo file per evitare di leggere le variabili `.env` in modo sparso dentro tutto il progetto.

---

### `main.py`

Questo file è il punto di ingresso dell'app FastAPI.

Si occupa di:

* creare l'app FastAPI
* configurare il CORS
* collegare il router della chat
* creare gli endpoint `/` e `/health`

Endpoint disponibili:

```text
GET /
GET /health
POST /chat/travel-agent
```

---

### `chat_router.py`

Questo file contiene il router della chat.

Riceve una richiesta con questa struttura:

```json
{
  "messages": [
    {
      "role": "user",
      "content": "Vorrei organizzare un viaggio a Roma"
    }
  ]
}
```

Poi crea una istanza di `Agent` e chiama:

```python
agent.run(messages=request.messages)
```

Infine restituisce la risposta generata dall'Agent.

---

### `agent_service.py`

Questo file contiene la classe `Agent`.

È il cuore del progetto.

Si occupa di:

* leggere la modalità `test` o `prod`
* preparare la lista dei tool
* creare l'agente LangGraph in modalità produzione
* ricevere i messaggi dell'utente
* scegliere la risposta corretta in modalità test
* invocare l'agente reale in modalità produzione

Tool collegati:

```text
chain_historical_expert
flights_finder
hotels_finder
chain_travel_plan
```

---

## Tools

### `chain_historical_expert.py`

Tool per rispondere a domande storiche e culturali.

Esempio di richiesta:

```text
Raccontami la storia dell'antica Roma
```

In modalità test restituisce una risposta simulata.

In modalità produzione usa OpenAI tramite LangChain.

---

### `chain_travel_plan.py`

Tool per creare un piano viaggio.

Input principali:

* data di inizio
* data di fine
* destinazione
* numero adulti
* numero bambini
* stile del viaggio
* budget
* attività preferite
* restrizioni alimentari

L'output è strutturato per giornate, con:

* mattina
* pomeriggio
* sera

---

### `flights_finder.py`

Tool per cercare voli.

Input principali:

* aeroporto di partenza
* aeroporto di arrivo
* data di andata
* data di ritorno
* numero adulti
* numero bambini

In modalità test restituisce voli simulati.

In modalità produzione usa SerpApi Google Flights.

---

### `hotels_finder.py`

Tool per cercare hotel.

Input principali:

* destinazione
* data check-in
* data check-out
* numero adulti
* numero bambini
* classe hotel

Ho aggiunto una validazione su `hotel_class`:

```text
hotel_class deve essere tra 2 e 5
```

Se viene inserito un valore non valido, Pydantic restituisce un errore di validazione.

---

## Tracing

La traccia del progetto suggerisce di inserire `print` per controllare l'esecuzione del codice.

Ho aggiunto tracing in più punti:

* `chat_completion`
* `Agent.__init__`
* `Agent.run`
* `chain_historical_expert`
* `chain_travel_plan`
* `flights_finder`
* `hotels_finder`

Esempio di output nel terminale:

```text
********************************************************************************
Agent.run
********************************************************************************
api_mode: test
messages: [...]
```

Questo permette di capire quale parte del codice viene eseguita durante una richiesta.

---

## Avvio API Python

Per avviare il server FastAPI:

```bash
poetry run uvicorn travel_agent_api.main:app --reload --port 8080
```

L'API sarà disponibile su:

```text
http://127.0.0.1:8080
```

Documentazione Swagger:

```text
http://127.0.0.1:8080/docs
```

Health check:

```text
http://127.0.0.1:8080/health
```

---

## Test da Swagger UI

Aprire:

```text
http://127.0.0.1:8080/docs
```

Testare:

```text
POST /chat/travel-agent
```

Body di esempio:

```json
{
  "messages": [
    {
      "role": "user",
      "content": "Cerco un hotel 4 stelle a Roma centro"
    }
  ]
}
```

Risposta attesa in modalità test:

```json
[
  {
    "role": "user",
    "content": "Cerco un hotel 4 stelle a Roma centro"
  },
  {
    "type": "ai",
    "role": "assistant",
    "content": "🏨 Modalità test: ho riconosciuto una richiesta sugli hotel. In produzione userei il tool hotels_finder per cercare strutture reali."
  }
]
```

---

## Test con Laravel

Il client Laravel invia le richieste a:

```text
http://127.0.0.1:8080/chat/travel-agent
```

Per usare il client Laravel:

```bash
composer install
npm install
npm run dev
php artisan serve
```

Poi aprire:

```text
http://localhost:8000
```

Prima di usare Laravel, l'API Python deve essere già avviata sulla porta `8080`.

---

## Esempi di prompt

### Hotel

```text
Cerco un hotel 4 stelle a Roma centro
```

### Voli

```text
Cerco voli da FCO a CDG
```

### Piano viaggio

```text
Vorrei organizzare un viaggio culturale a Roma
```

### Storia e cultura

```text
Raccontami la storia dell'antica Roma
```

---

## Comandi utili

Controllare sintassi Python:

```bash
poetry run python -m py_compile src/travel_agent_api/config.py
poetry run python -m py_compile src/travel_agent_api/main.py
poetry run python -m py_compile src/travel_agent_api/routes/chat_router.py
poetry run python -m py_compile src/travel_agent_api/services/agent_service.py
poetry run python -m py_compile src/travel_agent_api/tools/chain_historical_expert.py
poetry run python -m py_compile src/travel_agent_api/tools/chain_travel_plan.py
poetry run python -m py_compile src/travel_agent_api/tools/flights_finder.py
poetry run python -m py_compile src/travel_agent_api/tools/hotels_finder.py
```

Avviare API:

```bash
poetry run uvicorn travel_agent_api.main:app --reload --port 8080
```

Installare dipendenze:

```bash
poetry install
```

Controllare stato Git:

```bash
git status
```

---

## Modifiche personali apportate

Rispetto alla traccia base, ho aggiunto alcune personalizzazioni:

1. **Configurazione centrale con `config.py`**
   Le impostazioni principali sono raccolte in un unico file.

2. **Modalità `test` e `prod`**
   Il progetto può essere testato senza chiamare API esterne.

3. **Risposte simulate nei tool**
   I tool restituiscono dati demo in modalità test.

4. **Tracing esteso**
   Ho aggiunto `print` per capire quali funzioni vengono eseguite.

5. **Validazione su `hotel_class`**
   La classe hotel deve essere compresa tra 2 e 5.

6. **Compatibilità con Laravel**
   L'endpoint `/chat/travel-agent` restituisce una lista di messaggi compatibile con il componente Livewire del client web.

---

## Cosa ho imparato

Con questo progetto ho imparato a:

* creare una API con FastAPI
* usare Poetry per gestire un progetto Python
* configurare CORS per collegare frontend e backend
* creare router modulari
* usare Pydantic per validare le richieste
* creare tool con LangChain
* collegare più tool a un Agent
* usare LangGraph con `create_react_agent`
* separare modalità test e produzione
* proteggere le chiavi API con `.env`
* integrare una API Python con un frontend Laravel
* leggere il tracing nel terminale per capire il flusso del codice

---

## Stato finale

Il progetto finale espone una API Python capace di ricevere messaggi da Swagger UI o da un client Laravel.

In modalità test, l'API riconosce il tipo di richiesta e risponde con messaggi simulati.

In modalità produzione, l'Agent può usare OpenAI, LangChain, LangGraph e SerpApi per cercare informazioni reali e generare risposte più complete.
