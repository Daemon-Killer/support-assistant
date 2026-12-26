from sentence_transformers import SentenceTransformer
from search_dense import search_dense
from search_lexical import load_chunks, search as search_lexical
import json
from  pathlib import Path



def reciprocal_rank_fusion(lexical_results:list[dict],dense_results:list[dict],rrf_k:int=60,k:int =5)->list[dict]:
    scores:dict[str,float] = {}
    lexical_ranks:dict[str,int] = {}
    dense_ranks:dict[str,int] = {}
    items_by_id :dict[str,dict] = {}
    for label,result_list in (("lexical",lexical_results),("dense",dense_results)):
        seen_in_list:set[str] = set()
        rank = 0
        for item in result_list:
            chunk_id = item["chunk_id"]
            if chunk_id in seen_in_list:
                continue
            seen_in_list.add(chunk_id)
            rank+=1
            if label == "lexical":
                lexical_ranks[chunk_id] = rank
            else:
                dense_ranks[chunk_id] = rank
            scores[chunk_id] = scores.get(chunk_id,0)+ 1.0/(rrf_k+rank)
            if chunk_id not in items_by_id:
                items_by_id[chunk_id] = item
    results = [
        {
            **items_by_id[cid],"rrf_score":score,
            "lexical_rank":lexical_ranks.get(cid),
            "dense_rank":dense_ranks.get(cid),
        } for cid,score in scores.items()
    ]
    results.sort(key=lambda r:(-r["rrf_score"],r["source_id"],r["chunk_id"]))
    return results[:k]


def search_hybrid(query:str,tenant:str,k:int=5,candidate_k:int=20,version:str|None = None,chunks=None,model=None,rrf_k :int = 60)->dict:
    if chunks is None:
        chunks = load_chunks()
    search_res = search_lexical(query,chunks,tenant,k=candidate_k,version=version)
    dense_res = search_dense(query,tenant,k=candidate_k,version=version,model=model)
    results = reciprocal_rank_fusion(search_res,dense_res,rrf_k=rrf_k,k=k)
    return {
        "lexical":search_res[:k],
        "dense":dense_res[:k],
        "fused":results
    }


if __name__ == "__main__":
    chunks = load_chunks()
    manifest_path = Path("corpus/embeddings/embedding_manifest.json")
    question_path = Path("eval/retrieval_dev_questions.jsonl")
    report_path = Path("eval/hybrid_day_43.json")
    with open(manifest_path,"r",encoding="utf-8") as f:
        manifest = json.load(f)
    model_id  = manifest["model_id"]
    questions = []
    model = SentenceTransformer(model_id,device="cpu")
    with open(question_path,"r",encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            if row["question_id"] in {"q-01","q-17"}:
                questions.append(row)
    res = []
    for q in questions:
        r = search_hybrid(q["query"],q["tenant"],k=5,chunks=chunks,model=model)
        lexical = [{"chunk_id":i["chunk_id"],"source_id":i["source_id"],"score":i["score"]} for i in r["lexical"]]
        dense = [{"chunk_id":i["chunk_id"],"source_id":i["source_id"],"score":i["score"]} for i in r["dense"]]
        fused = [{"chunk_id":i["chunk_id"],"source_id":i["source_id"],"rrf_score":i["rrf_score"],"lexical_rank":i["lexical_rank"],"dense_rank":i["dense_rank"]} for i in r["fused"]]
        data = {
            "lexical":lexical,
            "dense":dense,
            "fused":fused,
            "question_id":q["question_id"],
            "question_type":q["question_type"],
            "query":q["query"],
            "tenant":q["tenant"],
            "expected_source_ids":q["expected_source_ids"],
        }
        res.append(data)
    with open(report_path,"w",encoding="utf-8") as f:
        json.dump(res,f,indent=2)