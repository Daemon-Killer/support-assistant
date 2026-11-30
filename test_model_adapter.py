from model_adapter import generate_reply
import httpx
import pytest


def test_model_retry_and_deadline():
    now = [0.0]
    seen_timeouts= []
    def fake_clock():
        return now[0]

    def fake_sleep(dt:float):
        now[0]+=dt

    def fake_transport(url,payload,timeout_s):
        seen_timeouts.append(timeout_s)
        if len(seen_timeouts)==1:
            now[0]+=0.4
            raise httpx.ReadTimeout("slow")
        return httpx.Response(200,json={"response":"auth"},request = httpx.Request("POST",url))
    res = generate_reply("Login fails",'live local',per_attempt_timeout_s=0.6,total_budget_s=1.0,backoff_s=0.15,transport=fake_transport,clock=fake_clock,sleep=fake_sleep)
    assert res.ok==True
    assert res.attempts==2
    assert res.text=='auth'
    assert seen_timeouts==[0.6,pytest.approx(0.45)]
    
def test_cancelled_during_backoff():
    reqs = [0]
    cancelled = [False]
    def fake_transport(url,payload,timeout_s):
        reqs[0]+=1
        raise httpx.ConnectError("down")
    def fake_sleep(dt:float):
        cancelled[0] = True
    res = generate_reply("Login fails",'live local',transport=fake_transport,sleep=fake_sleep,is_cancelled=lambda:cancelled[0])
    assert reqs[0]==1
    assert res.ok == False
    assert res.error_type=="caller_cancelled"

def test_invalid_json_not_retried():
    def fake_transport(url,payload,timeout_s):
        return httpx.Response(200,text="not:json",request=httpx.Request("POST",url))
    res = generate_reply("login fails",'live local',transport=fake_transport)
    assert res.ok==False
    assert res.attempts==1
    assert res.error_type=='invalid_response'
def test_all_attempts_fail_timeout():
    now = [0.0]
    def fake_clock():
        return now[0]

    def fake_sleep(dt:float):
        now[0]+=dt

    def fake_transport(url,payload,timeout_s):
        raise httpx.ReadTimeout("slow")
    res = generate_reply("login fails",'live local',transport=fake_transport,clock=fake_clock,sleep=fake_sleep)
    assert res.ok is False
    assert res.attempts==3
    assert res.error_type=='timeout_exhausted'
def test_client_error_not_retried():
    def fake_transport(url,payload,timeout_s):
        return httpx.Response(400,json={"error":"bad"},request=httpx.Request("POST",url))
    res = generate_reply("login fails",'live local',transport=fake_transport)
    assert res.ok is False
    assert res.attempts ==1
    assert res.error_type =='client_error_non_retryable'
