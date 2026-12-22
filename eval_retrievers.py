from search_dense import exact_cosine_search, load_tenant_slice
import search_lexical
from search_lexical import load_chunks,search
import numpy as np
import time 
from pathlib import Path
from sentence_transformers import SentenceTransformer
import json

def dedupe_sources(source_ids:list[str])->list[str]:
    sources = list(dict.fromkeys(source_ids))
    return sources

def score_query(retrieved_sources:list[str],expected_sources:list[str]|set[str],k:int=5)->dict:
    unique_sources = dedupe_sources(retrieved_sources)
    top_k = unique_sources[:k]
    expected = set(expected_sources)
    if len(expected)==0:
        return {
            "recall":None,
            "hit":None,
            "rr":None
        }
    recall = len(set(top_k) & expected) / len(expected)
    hit = 1.0 if any(s in expected for s in top_k) else 0.0
    rr = 0.0
    for rank,src in enumerate(top_k,1):# what is 1 here not index right 
        if src in expected:
            rr = 1/rank
            break
    return {
        "recall":recall,
        "hit":hit,
        "rr":rr
    }

def summarize_slice(rows:list[dict])->dict:
    latency = [r["latency_ms"] for r in rows]
    scored = [r for r in rows if r["recall"] is not None]
    return {
        "count":len(rows),
        "recall_at_k":sum(r["recall"] for r in scored)/len(scored) if scored else None,
        "hit_at_k":sum(r["hit"] for r in scored)/len(scored) if scored else None,
        "mrr":sum(r["rr"] for r in scored)/len(scored) if scored else None,
        "p50_ms":round(float(np.percentile(latency,50)),2) if latency else 0.0,
        "p95_ms":round(float(np.percentile(latency,95)),2) if latency else 0.0,
    }

def run_comparison(k:int = 5):
    questions = []
    with open(Path("eval/retrieval_dev_questions.jsonl"),"r",encoding="utf-8") as f:
        for _,line in enumerate(f,1):
            if not line.strip():
                continue
            q = json.loads(line)
            questions.append(q)
        
    chunks = load_chunks()
    with open(Path("corpus/embeddings/embedding_manifest.json"),"r",encoding="utf-8") as f:
        manifest = json.load(f)
    model = SentenceTransformer(manifest["model_id"],device="cpu")
    slices = {t:load_tenant_slice(t) for t in ("acme_science","beta_eng")}
    bm25_rows = []
    dense_rows = []
    for q in questions:
        t0 = time.perf_counter()
        hits = search(q["query"],chunks,q["tenant"],k=k)  
        ms = (time.perf_counter()-t0)*1000
        ids = [h["source_id"] for h in hits]
        metrics = score_query(ids,q["expected_source_ids"],k=k)
        bm25_rows.append({
            **metrics,
            "question_id":q["question_id"],
            "question_type":q["question_type"],
            "answerable":q["answerable"],
            "tenant":q["tenant"],
            "query":q["query"],
            "expected_source_ids":q["expected_source_ids"],
            "retrieved_sources":ids,
            "top_1_score":hits[0]["score"] if hits else 0.0,
            "top1_preview":hits[0]["text"][:200] if hits else "",
            "latency_ms":round(ms,3),
        })
        mat,recs = slices[q["tenant"]]
        t0 = time.perf_counter()
        q_vec = model.encode([q["query"]],normalize_embeddings=manifest["normalize"],show_progress_bar=False)[0] # why query must be a list or just plan text works 
        hits = exact_cosine_search(q_vec,mat,recs,k)
        ms = (time.perf_counter()-t0)*1000
        dense_ids = [h["source_id"] for h in hits]
        metrics = score_query(dense_ids,q["expected_source_ids"],k)
        dense_rows.append({
            **metrics,
            "question_id":q["question_id"],
            "question_type":q["question_type"],
            "answerable":q["answerable"],
            "tenant":q["tenant"],
            "query":q["query"],
            "expected_source_ids":q["expected_source_ids"],
            "retrieved_sources":dense_ids,
            "top_1_score":hits[0]["score"] if hits else 0.0,
            "top1_preview":hits[0]["text"][:200] if hits else "",
            "latency_ms":round(ms,3),
        })

    summary ={}
    for name,rows in [("bm25",bm25_rows),("dense",dense_rows)]:
        summary[name] = {
            "overall":summarize_slice([r for r in rows if r["answerable"]]),
            "exact_id":summarize_slice([r for r in rows if r["question_type"]=="exact_id"]),
            "paraphrase":summarize_slice([r for r in rows if r["question_type"]=="paraphrase"]),
            "unanswerable":summarize_slice([r for r in rows if not r["answerable"]]),
        }
    print(json.dumps(summary,indent=2))
    with open(Path("eval/retriever_comparison.json"),"w",encoding="utf-8") as f:
        res_dict = {
            "k":k,
            "dense_model":manifest["model_id"],
            "normalize":manifest["normalize"],
            "summary":summary,
            "bm25":bm25_rows,
            "dense":dense_rows
        }
        json.dump(res_dict,f,indent=2)
        

if __name__ == "__main__": run_comparison()