from textwrap import dedent
import json
import httpx
from pathlib import Path
from typing import Literal,Any,Callable
from dataclasses import dataclass
import time
@dataclass

class AdapterResponse:
    ok:bool
    mode:Literal["live local","fixture"] # live local means the running ollama running model locally fixture is getting from a fixed json 
    settings:dict[str,int]
    model:str
    text:str|None = None
    error:str | None = None
    error_type:Literal["timeout_exhausted","invalid_response","caller_cancelled","fixture_error","client_error_non_retryable","http_or_network_error"] | None = None
    attempts: int = 0
    elapsed_ms:float  = 0.0
    input_tokens :int|None = None
    output_tokens :int | None = None 
    done_reason :str | None = None 
    truncated: bool = False
    tokens_missing: bool = False
def _default_transport(url:str,payload:dict[str,Any],timeout_s:float)->httpx.Response:
    return httpx.post(url,json=payload,timeout=timeout_s)



def generate_reply(prompt:str,mode:Literal["live local","fixture"],model:str="qwen3:1.7b",fixture_path:str | Path = Path("fixtures/day15.json"),
                   *,num_predict:int|None = 128,per_attempt_timeout_s:float=30.0,total_budget_s:float=60.0,max_attempts:int=3,backoff_s:float=0.15,
                   transport:Callable[[str,dict[str,Any],float],httpx.Response]=_default_transport,clock:Callable[[],float]=time.monotonic,sleep:Callable[[float],None]=time.sleep,is_cancelled:Callable[[],bool]=lambda:False) -> AdapterResponse:
    settings = {"num_ctx":2048,"concurrency":1,"temperature":0}
    if num_predict is not None:
        settings["num_predict"] = num_predict
    payload = {"prompt":prompt,"model":model,"stream":False,"options":{"num_ctx":settings["num_ctx"],"temperature":settings["temperature"]}}
    if num_predict is not None:
        payload["options"]["num_predict"] = num_predict
    url = "http://localhost:11434/api/generate"
    def elapsed_ms(start_s):
        return round(max(0.0,clock()-start_s)*1000,2)
    
    if mode == "live local":
        start_s = clock()
        deadline = start_s+total_budget_s
        last_error_type = "timeout_exhausted"
        last_error = "Time budget exhaused"
        for attempt in range(1,max_attempts+1):
            if is_cancelled() == True:
                return  AdapterResponse(ok=False,mode='live local',settings=settings,model=model,error="Req cancelled by caller",error_type="caller_cancelled",attempts=attempt-1,elapsed_ms=elapsed_ms(start_s))
            remaining = deadline-clock()
            if remaining<=0:
                return AdapterResponse(ok=False,mode='live local',settings=settings,model=model,error=last_error,error_type=last_error_type,attempts=attempt-1,elapsed_ms=elapsed_ms(start_s))
            attempt_timeout = min(per_attempt_timeout_s,remaining)
            try:
                response = transport(url,payload,attempt_timeout)
                response.raise_for_status()
                data  = response.json()
                if not isinstance(data,dict):
                    raise ValueError("data is not of dict type ")
                if not isinstance(data.get("response"),str):
                    raise ValueError("response is not of type str")
                input_tokens = data.get("prompt_eval_count")
                output_tokens = data.get("eval_count")
                return AdapterResponse(ok = True,mode = "live local",settings=settings,model=model,text = data["response"],attempts=attempt,elapsed_ms =round(max(0.0,clock()-start_s)*1000,2)
                                       ,input_tokens = input_tokens,output_tokens = output_tokens,done_reason = data.get("done_reason"),truncated=data.get("done_reason")=="length",tokens_missing=input_tokens is None or output_tokens is None)
            except (ValueError,json.JSONDecodeError)as err:
                return AdapterResponse(ok = False,mode = "live local",settings=settings,model=model,error=str(err),error_type="invalid_response",attempts=attempt,elapsed_ms=elapsed_ms(start_s))
            except httpx.HTTPStatusError as err:
                status = err.response.status_code
                if 400<=status<500 and status not in (408,429):
                    return AdapterResponse(ok = False,mode='live local',settings=settings,
                    model = model,error=str(err),error_type='client_error_non_retryable',attempts=attempt,elapsed_ms=elapsed_ms(start_s))
                last_error_type ,last_error = "http_or_network_error",str(err)
            except httpx.TimeoutException as err:
                last_error_type,last_error = 'timeout_exhausted',str(err)
                # return AdapterResponse(ok = False,mode='live local',settings=settings,
                # model = model,error=str(err),error_type='timeout_exhausted',attempts=attempt)
            except httpx.HTTPError as err:
                last_error_type ,last_error = "http_or_network_error",str(err)
            if attempt==max_attempts:
                break
            remaining = deadline-clock()
            if(remaining<=0):
                return AdapterResponse(ok=False,mode='live local',settings=settings,model=model,error_type='timeout_exhausted',error="Time budget exhaused",attempts=attempt,elapsed_ms=round(max(0.0,clock()-start_s)*1000,2))
            sleep(min(backoff_s,remaining))
        return AdapterResponse(ok=False,mode='live local',settings=settings,model=model,error_type=last_error_type,error=last_error,attempts = max_attempts,elapsed_ms=round(max(0.0,clock()-start_s)*1000,2))
    elif mode == "fixture": 
        try:
            fixture_path = Path(fixture_path).read_text(encoding="utf-8")
            data = json.loads(fixture_path)
            return AdapterResponse(ok = True,mode = "fixture",settings = data.get("settings",settings),model = data.get("model",model),text = data["text"])
        except (FileNotFoundError,OSError,KeyError,json.JSONDecodeError) as err:
            return AdapterResponse(ok = False,mode = "fixture",settings=settings,model=model,error = str(err),error_type='fixture_error')
    else:
        raise ValueError(f"Unsupported mode: {mode}")

if __name__ == "__main__":
    res = generate_reply("for the ticket : Requested resource is at capacity this belongs to which category bug,network,outage,storage,auth","live local")
    print(res)
