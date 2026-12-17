import numpy as np
from pathlib import Path
def exact_cosine_search(query_vec:np.ndarray,matrix:np.ndarray,records:list[dict],k:int=5)->list[dict]: #query vec is 1d because its encoding a simple query question and matrix is 2d done yesterday in embedchunks (n,384) where each row represents a specific chunk i think n would be 1041 here since we had that many chunks i guess
    if len(records)==0:
        return []
    q_norm = np.linalg.norm(query_vec)
    matrix_norms = np.linalg.norm(matrix,axis=1,keepdims=True)
    if q_norm==0:
        raise ValueError("query has non zero norm row")
    if np.any(matrix_norms==0):
        raise ValueError("Matrix has a zero norm row")
    M_norm = matrix/matrix_norms
    Q_norm = query_vec/q_norm
    score = M_norm @ Q_norm
    results = [{**rec,"score":float(s)} for rec,s in zip(records,score)] #zip(score) should return s which is row vise the 384 vector distribtuion i am hoping right 
    results.sort(key = lambda r:(-r["score"],r["chunk_id"]))
    return results[:k]

def load_tenant_slice(tenant:str,version:str|None = None,embeddings_dir:Path=Path("corpus/embeddings"),chunks_path:Path=Path("corpus/chunks_heading.jsonl"))->tuple[np.ndarray,list[dict]]:
    pass

def search_dense(query:str,tenant:str,k:int=5,version:str|None=None,model=None,embeddings_dir:Path = Path("corpus/embeddings"),chunks_path:Path=Path("corpus/chunks_heading.jsonl"))->list[dict]:
    pass