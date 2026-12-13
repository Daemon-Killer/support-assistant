from collections import Counter
import math
import json
import re
from pathlib import Path
def tokenize(text:str)->list[str]:
    return re.findall(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", text.lower())
def load_chunks(path:Path=Path("corpus/chunks_heading.jsonl"))->list[dict]:
    chunks = []
    with open(path,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,1):
            if not line.strip():
                continue
            record = json.loads(line)
            chunks.append(record)
    return chunks
def search(query:str,chunks:list[dict],tenant:str,k:int=5,version:str|None=None)->list[dict]:
    filtered = []
    for c in chunks:
        if tenant==c["tenant"] and (version is None or str(c["version"])==str(version)):
            filtered.append(c)
    if not filtered:
        return []
    q_terms = tokenize(query)
    if not q_terms:
        return []
    doc_tokens = [tokenize(c["text"]) for c in filtered]
    N = len(filtered)
    avgdl = sum(len(t) for t in doc_tokens) /N
    df = Counter(term for toks in doc_tokens for term in set(toks)) # is this a nested loop thingy 
    results = []
    for chunks,toks in zip(filtered,doc_tokens):
        tf_map = Counter(toks)
        dl = len(toks)
        score  = 0.0
        for term in q_terms:
            if tf:=tf_map.get(term,0):
                k1 = 1.5
                b = 0.75
                idf = math.log(1+(N-df[term]+0.5)/(df[term]+0.5))
                score+=(idf*(tf*(k1+1))/(tf+k1*(1-b+b*(dl/avgdl))))
        if score>0:
            results.append({
                "chunk_id":chunks["chunk_id"],
                "source_id":chunks["source_id"],
                "tenant":tenant,
                "version":chunks["version"],
                "heading_path":chunks["heading_path"],
                "score":round(score,4),
                "text":chunks["text"]
            })

    results.sort(key = lambda r:r["score"],reverse=True) 
    return results[:k]
     

if __name__ == "__main__":
    path = Path("eval/retrieval_dev_questions.jsonl")
    res = []
    rankings = []
    top1,top5,answerable = 0,0,0
    with open(path,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,1):
            if not line.strip():
                continue
            record = json.loads(line)
            res.append(record)
    chunks  = load_chunks()
    for q in res:
        hits = search(q["query"],chunks,q["tenant"],k=5)
        expected = set(q["expected_source_ids"])
        if expected:
            answerable+=1
            if hits and hits[0]["source_id"] in expected:
                top1+=1
            if any(h["source_id"] in expected for h in hits):
                top5+=1
        rankings.append({
            "question_id":q["question_id"],
            "query":q["query"],
            "expected":q["expected_source_ids"],
            "hits":[{"source_id":h["source_id"],"score":h["score"],"chunk_id":h["chunk_id"]} for h in hits]
        })
    with open(Path("eval/bm25_rankings.jsonl"),"w",encoding="utf-8",newline="\n") as out:
        for r in rankings:
            out.write(json.dumps(r)+"\n")
    print(f"Top-1: {top1}/{answerable}, Top-5: {top5}/{answerable}")
