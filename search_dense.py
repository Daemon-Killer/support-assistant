from sentence_transformers import SentenceTransformer
from numpy import float32
import json
import numpy as np
from pathlib import Path
def exact_cosine_search(query_vec:np.ndarray,matrix:np.ndarray,records:list[dict],k:int=5)->list[dict]: #query vec is 1d because its encoding a simple query question and matrix is 2d done yesterday in embedchunks (n,384) where each row represents a specific chunk i think n would be 1041 here since we had that many chunks i guess
    if len(records)==0:
        return []
    q_norm = np.linalg.norm(query_vec) # finds the magnitude for eg vec [3,4] q_norm is 5 4^2 and 5^2 sqrt
    matrix_norms = np.linalg.norm(matrix,axis=1,keepdims=True) # our (n,384) type vectors axis 1 makes it row wise else col wise eg [[4,5],[0,2]] matrix norms returns [[5],[2]] else it would sqrt 29 
    if q_norm==0:
        raise ValueError("query has zero norm row")
    if np.any(matrix_norms==0):
        raise ValueError("Matrix has a zero norm row")
    M_norm = matrix/matrix_norms
    Q_norm = query_vec/q_norm
    score = M_norm @ Q_norm
    results = [{**rec,"score":float(s)} for rec,s in zip(records,score)] #zip(score) should return s which is row vise the 384 vector distribtuion i am hoping right 
    results.sort(key = lambda r:(-r["score"],r["chunk_id"]))
    return results[:k]

def load_tenant_slice(tenant:str,version:str|None = None,embeddings_dir:Path=Path("corpus/embeddings"),
                    chunks_path:Path=Path("corpus/chunks_heading.jsonl"))->tuple[np.ndarray,list[dict]]:
    vector_by_key = {}
    text_by_chunk_id = {}
    records = []
    vectors = []
    vector_dir = embeddings_dir/"vector_cache.jsonl"
    with open(vector_dir,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,1):
            if not line.strip():
                continue
            record = json.loads(line)
            vector_by_key[record["cache_key"]] = record["vector"]
            
    with open(chunks_path,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,1):
            if not line.strip():
                continue
            record = json.loads(line)
            text_by_chunk_id[record["chunk_id"]] = record["text"]
            
            # records.append(chunk_metadata)
    chunk_embeddings_path = embeddings_dir/"chunk_embeddings.jsonl"
    with open(chunk_embeddings_path,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,1):
            if not line.strip():
                continue
            record = json.loads(line)
            if record["tenant"]!=tenant or (version is not None and record["version"]!=version):
                continue
            vectors.append(vector_by_key[record["cache_key"]])
            chunk_metadata = {
                "chunk_id": record["chunk_id"],
                "source_id": record["source_id"],
                "document_hash": record["document_hash"],
                "tenant": record["tenant"],
                "version": record["version"],
                "text": text_by_chunk_id[record["chunk_id"]]
                }
            records.append(chunk_metadata)
    if not vectors:
        return (np.empty((0,0),dtype=np.float32),[])
    else:
        return (np.array(vectors,dtype=float32),records)

def search_dense(query:str,tenant:str,k:int=5,version:str|None=None,model=None,embeddings_dir:Path = Path("corpus/embeddings"),
                chunks_path:Path=Path("corpus/chunks_heading.jsonl"))->list[dict]:
    manifest = embeddings_dir/"embedding_manifest.json"
    with open(manifest,"r",encoding="utf-8") as f:
        res = json.load(f)
            
    if model is None:
        model = SentenceTransformer(res["model_id"],device="cpu")    
    matrix,records = load_tenant_slice(tenant,version,embeddings_dir,chunks_path)
    if not records:
        return []
    vecs = model.encode([query],batch_size=32,
                    normalize_embeddings=res["normalize"],
                    show_progress_bar=False)
    result = exact_cosine_search(vecs[0],matrix,records,k=k)
    return result