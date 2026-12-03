from model_adapter import generate_reply
from api import get_adapter, classify, app
from fastapi.testclient import TestClient
import httpx
client = TestClient(app)

def test_injected_timeout():
    def fake_transport(url,payload,timeout_s):
        raise httpx.ReadTimeout("slow")
    def fake_adapter(prompt,mode,**kwargs):
        return generate_reply(prompt,mode,**kwargs,transport=fake_transport,clock=lambda:0.0,sleep=lambda _:None)

    app.dependency_overrides[get_adapter] = lambda: fake_adapter # wherever get_adapter is being called swap that function to fake_adapter ie inst of get_adapter fn now fake_adapter will be called for tests 
    try:
        res = client.post("/tickets/classify",json={"title":"Login fails","mode":"live local"})
        assert res.status_code==504
        assert res.json()["error_type"] == "timeout_exhausted"
        assert res.json()["attempts"]==3
    finally:
        app.dependency_overrides.clear()

def test_classify_fixture():
    res =client.post("/tickets/classify/",json={"title":"Login fails","mode":"fixture"})
    assert res.status_code==200
    assert res.json()["source_mode"] == "fixture"
    assert res.json()["category"]=="auth"


def test_classify_blank_title_returns_422():
    res = client.post("tickets/classify",json={"title":"  "})
    assert res.status_code==422

def test_classify_malformed_model_json():
     def fake_transport(url,payload,timeout_s):
        return httpx.Response(200,json={"response":"not-json"},request=httpx.Request("POST",url))
     def fake_adapter(prompt,mode,**kwargs):
        return generate_reply(prompt,mode,**kwargs,transport=fake_transport,clock=lambda:0.0,sleep=lambda _:None)

     app.dependency_overrides[get_adapter] = lambda: fake_adapter
     try:
        res = client.post("/tickets/classify",json={"title":"Login fails","mode":"live local"})
        assert res.status_code==502
        assert res.json()["error_type"] == "syntax"
     finally:
        app.dependency_overrides.clear()
# def test_classify_timeout_bounded():
#     pass


def test_classify_outage_bounded():
     def fake_transport(url,payload,timeout_s):
        raise httpx.ConnectError("down")
     def fake_adapter(prompt,mode,**kwargs):
        return generate_reply(prompt,mode,**kwargs,transport=fake_transport,clock=lambda:0.0,sleep=lambda _:None)

     app.dependency_overrides[get_adapter] = lambda: fake_adapter
     try:
        res = client.post("/tickets/classify",json={"title":"Login fails","mode":"live local"})
        assert res.status_code==502
        assert res.json()["error_type"] == "http_or_network_error"
        assert res.json()["attempts"]==3
     finally:  
        app.dependency_overrides.clear()