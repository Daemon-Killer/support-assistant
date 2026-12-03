from pathlib import Path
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
class ClassifyRequest(BaseModel): # sort of like a interface where you dont need to check for nullable etc Fastapi does that for me 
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
def classify(req:ClassifyRequest,adapter=Depends(get_adapter)): # adapter is not a reserved keyword; basically it means before calling classify() call getAdapter and returns its value ie generate_reply and return it here
    if not req.title.strip():
        raise HTTPException(status_code=422,detail="item must not be empty")
    model_name = os.getenv("MODEL_NAME","qwen3:1.7b")
    prompt_txt = (Path(__file__).resolve().parent/"prompts"/"v4_structured.txt").read_text(encoding="utf-8").format(title=req.title.strip())

    res = adapter(prompt_txt,req.mode,model=model_name,num_predict=512,fixture_path=Path(__file__).resolve().parent/"fixtures"/"day20_classify.json")
    if not res.ok:
        code = 504 if res.error_type =="timeout_exhausted" else 502
        body = ClassifyResponse(ok=False,source_mode=res.mode,error_type=res.error_type,error=res.error,attempts=res.attempts,elapsed_ms=res.elapsed_ms)
        return JSONResponse(status_code=code,content=body.model_dump())
    val = validate_output(res.text or "",req.title)
    if not val.ok:
        return JSONResponse(status_code=502,content=ClassifyResponse(ok=False,source_mode=res.mode,error_type=val.error_type,error=val.error,attempts=res.attempts,elapsed_ms=res.elapsed_ms).model_dump()) # model_dump is just converting the ClassifyResponse Object to a serialzable dict for json.dumps
    if val.ok:
        return ClassifyResponse(ok=True,source_mode=res.mode,category=val.data.category,urgency=val.data.urgency,ticket_id=val.data.ticket_id,attempts=res.attempts,elapsed_ms=res.elapsed_ms)

