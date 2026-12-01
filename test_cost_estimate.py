import pytest

from cost_estimate import AttemptTokens,estimate_cost


def test_main():
    attempts = [
    AttemptTokens(150,10),
    AttemptTokens(150,25)
]
    res  = estimate_cost(attempts,input_rate_per_m=0.5,output_rate_per_m=1.5)
    assert res.estimated_api_cost_usd==pytest.approx(0.0002025)
    assert res.actual_local_api_spend_usd==0
    assert res.attempts_count==2

def test_missing_tokens():
    attempts = [
    AttemptTokens(None,10),
    AttemptTokens(150,25)
]
    res = estimate_cost(attempts,input_rate_per_m=0.5,output_rate_per_m=1.5)
    assert res.estimated_api_cost_usd==None
    assert res.total_input_tokens==None
    assert res.tokens_missing==True
    assert res.actual_local_api_spend_usd==0

def test_negative_tokens():
    attempts = [
    AttemptTokens(11,10),
    AttemptTokens(150,-1)
]
    with pytest.raises(ValueError):
        res = estimate_cost(attempts,input_rate_per_m=0.5,output_rate_per_m=1.5)
    # assert res.estimated_api_cost_usd==None CostEstimate call never happens for these to happen
    # assert res.total_input_tokens==None

