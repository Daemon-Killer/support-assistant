from dataclasses import dataclass
@dataclass
class AttemptTokens:
    input_tokens:int|None
    output_tokens:int|None

@dataclass
class CostEstimate:
    total_input_tokens:int|None
    total_output_tokens:int|None
    attempts_count:int
    tokens_missing:bool
    estimated_api_cost_usd:float|None
    actual_local_api_spend_usd:float=0.0




def estimate_cost(attempts,input_rate_per_m,output_rate_per_m):
    if len(attempts)==0:
        raise ValueError("Empty attempts")
    if input_rate_per_m<0 or output_rate_per_m<0:
        raise ValueError("rates are below 0")
    total_in = 0
    total_out = 0
    for attempt in attempts:
        if attempt.input_tokens is None or attempt.output_tokens is None:
            return CostEstimate(total_input_tokens=None,total_output_tokens=None,attempts_count = len(attempts),tokens_missing=True,estimated_api_cost_usd=None)
        if attempt.input_tokens<0 or attempt.output_tokens<0:
            raise ValueError("tokens are <0")
        total_in+=attempt.input_tokens
        total_out+=attempt.output_tokens

    cost = ((total_in*input_rate_per_m)+(total_out*output_rate_per_m))/1000000
    return CostEstimate(total_input_tokens=total_in,total_output_tokens=total_out,attempts_count=len(attempts),tokens_missing=False,estimated_api_cost_usd=cost)
        
