from normalizer import normalize_ticket
from fastapi import FastAPI, HTTPException
from typing import Any

app = FastAPI()

@app.post("/tickets/normalize")
def normalize(ticket: dict[str, Any]):
    try:
        cleanedTicket = normalize_ticket(ticket)
        return cleanedTicket
    except ValueError as err:
        raise HTTPException(status_code=422, detail=str(err))