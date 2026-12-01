from output_validator import validate_output
from model_adapter import generate_reply
import os
from typing import Literal
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Any
from fastapi import FastAPI,HTTPException, Depends
from normalizer import normalize_ticket

app = FastAPI()
class ClassifyRequest(BaseModel):
    title:str
    mode:Literal["live local","fixture"] = 'live local'
class ClassifyResponse(BaseModel):
    ok:bool
    source_mode:Literal["live local","fixture","fallback"]
    category:str|None = None
    urgency:str|None = None 
    error:str|None = None
    ticket_id: str|None = None
    error_type :str|None = None
    attempts: int = 0
    elapsed_ms:float=0.0

def get_adapter():
    return generate_reply
@app.post("/tickets/normalize")
def normalize(ticket:dict[str,Any]):
    try:
        cleanedTicket = normalize_ticket(ticket)
        return cleanedTicket
    except ValueError as err:
        raise HTTPException(status_code=422,detail=str(err))

@app.post("/tickets/classify",response_model=ClassifyResponse)
def classify(req:ClassifyRequest,adapter=Depends(get_adapter)):
    if not req.title.strip():
        raise HTTPException(status_code=422,detail="item must not be empty")
    model_name = os.getenv("MODEL_NAME","qwen3:1.7b")
    res = adapter(req.title.strip(),req.mode,model=model_name)
    val = validate_output(res.text or "",req.title)
    if not val.ok:
        return JSONResponse(status_code=502,content=ClassifyResponse(ok=False,source_mode=res.mode,error_type=val.error_type,error=val.error,attempts=res.attempts,elapsed_ms=res.elapsed_ms).model_dump()) # whats model dump?
    if val.ok:
        return ClassifyResponse(ok=True,source_mode=res.mode,category=val.data.category,urgency=val.data.urgency,ticket_id=val.data.ticket_id,attempts=res.attempts,elapsed_ms=res.elapsed_ms)

    if not res.ok:
        code = 504 if res.error_type =="timeout_exhausted" else 502
        body = ClassifyResponse(ok=False,source_mode=res.mode,error_type=res.error_type,error=res.error)
        return JSONResponse(status_code=code,content=body.model_dump())
    return ClassifyResponse(ok=True,source_mode=res.mode,category=res.text,attempts=res.attempts)

# TODO (Day 20):
# 1. Move `if not res.ok:` check BEFORE `validate_output(...)` so timeouts/outages return 504/502 with `res.error_type` (and add `attempts`/`elapsed_ms`), then remove the duplicate return on line 52.
# 2. Load & format `prompts/v4_structured.txt` with `req.title.strip()` and pass `num_predict=512` to `adapter(...)`.
# 3. Create `fixtures/day20_classify.json` + `test_api.py` (fixture, 422 blank title, malformed JSON, timeout, outage) and run 1 live-local call.
