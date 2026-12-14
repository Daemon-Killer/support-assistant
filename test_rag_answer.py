from chunker import count_tokens, load_tokenizer
from search_lexical import load_chunks 
from rag_answer import answer_question, validate_rag_response, select_passages
from model_adapter import AdapterResponse
import json
chunks = load_chunks()
tok = load_tokenizer()
def test_select_passages_respects_budget():
    hits = [
    {"chunk_id": "c1", "text": "apple " * 30},
    {"chunk_id": "c2", "text": "banana " * 30},
    {"chunk_id": "c3", "text": "cherry " * 30},
]
    retained = select_passages(hits,tok,context_budget=70)
    assert len(retained) ==2
    assert sum(count_tokens(tok,r["text"])for r in retained)<=70

def test_validate_accepts_grounded_citation():
    retained = [{"source_id":"doc-1"}]
    raw = json.dumps({"abstained":False,"answer":"OSn","citations":["doc-1"]})
    res = validate_rag_response(raw,retained)
    assert res["ok"] is True
    assert res["citations"] == ["doc-1"]

def test_validate_rejects_invented_citation():
    retained = [{"source_id":"yap"}]
    raw = json.dumps({"abstained":False,"answer":"OSn","citations":["son"]})
    res = validate_rag_response(raw,retained)
    assert res["ok"] is False
    assert res["error"] == "ungrounded_citation"

def test_answer_abstains_cleanly():
    def fake_reply(prompt,mode,num_predict=512):
        body = json.dumps({"abstained":True,"answer":"Insufficient evidence.","citations":[]})
        return AdapterResponse(ok=True,mode="fixture",settings={},model="fake",text=body,elapsed_ms=1.0)
    ans = answer_question("To be or not to be?","beta_eng",chunks,tok,reply_fn=fake_reply)
    assert ans["ok"] is True
    assert ans["abstained"] is True
    assert ans["citations"] ==[]