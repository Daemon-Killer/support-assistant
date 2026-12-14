from search_lexical import search
from model_adapter import generate_reply
import json
from chunker import count_tokens
def select_passages(hits,tok,context_budget=900):
    passages = []
    used_tokens = 0
    for hit in hits:
        tokens = count_tokens(tok,hit["text"])
        if used_tokens+tokens<=context_budget:
            passages.append(hit)
            used_tokens+=tokens
    return passages

def build_rag_prompt(question,retained):
    chunks = []
    for chunk in retained:
        chunks.append(f"[source_id={chunk["source_id"]}| chunk_id = {chunk["chunk_id"]}]\n{chunk["text"]}")
    prompt = "\n\n".join(chunks) if chunks else "(no chunks provided)"
    return (
        "Answer ONLY using the chunks below. Do not use outside knowledge. \n"
        "Return ONLY valid JSON with no markdown or extra text:\n"
        '{"abstained":false,"answer":"....","citations":["source_id"]}\n'
        "If the chunks do not support an answer, return:\n"
        '{"abstained":true,"answer":"Insufficient evidence.","citations":[]}\n\n'
        f"chunks:\n{prompt}\n\n"
        f"Question:{question}\n"
        "JSON:"
    )

def validate_rag_response(raw_text,retained):
    start,end = raw_text.find("{"),raw_text.rfind("}")
    if start==-1 or end ==-1:
        return {"ok":False,"error":"no_json"}
    try:
        data = json.loads(raw_text[start:end+1])
    except json.JSONDecodeError as err:
        return {"ok":False,"error":f"invalid_json:{err}"}
    abstained = data.get("abstained")
    answer = data.get("answer")
    citations = data.get("citations")
    if not isinstance(abstained,bool) or not isinstance(citations,list) or not isinstance(answer,str):
        return {"ok":False,"error":"invalid_schema"}
    allowed = {r["source_id"] for r in retained} # is this set shorthand 
    if abstained:
        if citations:
            return {"ok":False,"error":"abstained_with_citations"}
    else:
        if not citations or any(rid not in allowed for rid in citations):
            return {"ok":False,"error":"ungrounded_citation"}
    return {"ok":True,"abstained":abstained,"citations":citations,"answer":answer,"error":None}


def answer_question(question,tenant,chunks,tok,k=5,context_budget=900,version=None,mode="live local",reply_fn=generate_reply):
    hits = search(question,chunks,tenant,k=k,version=version)
    retained = select_passages(hits,tok,context_budget)
    prompt = build_rag_prompt(question,retained)
    res = reply_fn(prompt,mode,num_predict=512)
    base = {
        "question":question,
        "tenant":tenant,
        "retrieved_chunk_ids":[h["chunk_id"] for h in hits],
        "retained_chunk_ids":[r["chunk_id"] for r in retained],
        "retained_passages":retained,
        "elapsed_ms":res.elapsed_ms,
        "raw_text":res.text
    }
    if not res.ok or not res.text:
        return {**base,"ok":False,"abstained":False,"answer":None,"citations":[],"error":res.error}
    val = validate_rag_response(res.text,retained)
    return {
        **base, # is this sometihng like the spread operator in js
        "ok":val["ok"],
        "abstained":val.get("abstained",False),
        "answer":val.get("answer"),
        "citations":val.get("citations",[]),
        "error":val.get("error"),
    }