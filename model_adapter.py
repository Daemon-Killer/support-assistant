import json
import httpx
from pathlib import Path
from typing import Literal
from dataclasses import dataclass
@dataclass
class AdapterResponse:
    ok:bool
    mode:Literal["live local","fixture"] # live local means the running ollama running model locally fixture is getting from a fixed json 
    settings:dict[str,int]
    model:str
    text:str|None = None
    error:str | None = None


def generate_reply(prompt:str,mode:Literal["live local","fixture"],model:str="qwen3:1.7b",fixture_path:str | Path = Path("fixtures/day15.json")) -> AdapterResponse:
    settings = {"num_ctx":2048,"concurrency":1,"temperature":0}
    payload = {"prompt":prompt,"model":model,"stream":False,"options":{"num_ctx":settings["num_ctx"],"temperature":settings["temperature"]}}
    url = "http://localhost:11434/api/generate"
    if mode == "live local":
        try:
            response = httpx.post(url,json=payload,timeout=30.0)
            response.raise_for_status()
            data  = response.json()
            return AdapterResponse(ok = True,mode = "live local",settings=settings,model=model,text = data["response"])
        except httpx.HTTPError as err:
            print(f"failed : {err}")
            return AdapterResponse(ok = False,mode = "live local",settings=settings,model=model,error=str(err))
    elif mode == "fixture": 
        try:
            fixture_path = Path(fixture_path).read_text(encoding="utf-8")
            data = json.loads(fixture_path)
            return AdapterResponse(ok = True,mode = "fixture",settings = data.get("settings",settings),model = data.get("model",model),text = data["text"])
        except (FileNotFoundError,OSError,KeyError,json.JSONDecodeError) as err:
            return AdapterResponse(ok = False,mode = "fixture",settings=settings,model=model,error = str(err))
    else:
        raise ValueError(f"Unsupported mode: {mode}")

if __name__ == "__main__":
    res = generate_reply("for the ticket : Requested resource is at capacity this belongs to which category bug,network,outage,storage,auth","live local")
    print(res)
