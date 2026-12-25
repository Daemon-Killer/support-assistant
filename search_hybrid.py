from search_dense import search_dense
from search_lexical import load_chunks, search as search_lexical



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
