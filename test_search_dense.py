import numpy as np
import pytest
import json
from search_dense import exact_cosine_search, load_tenant_slice, search_dense
class FakeModel:
    def __init__(self,dim:int=3):
        self.calls = []
        self.last_normalize = None
    # def get_embedding_dimension(self):
    #     return self.dim
    def encode(self,texts,batch_size=32,normalize_embeddings=True,show_progress_bar=False):
        self.calls.append(list(texts))
        self.last_normalize = normalize_embeddings
        # vectors = []
        # for t in texts:
        #     k = list([0.0]*self.dim)
        #     k[0] = float(len(t))
        #     if self.dim>1:
        #         k[1] = float(sum(ord(c) for c in t))
        #         # arr.append(float(sum(ord(c) for c in t)))
        #     vectors.append(k)
        return np.array([[1.0,0.0]])
def test_matrix_cosine():
    query = np.array([1.0,0.0])
    matrix = np.array([[2.0,0.0],[1.0,1.0],[1.0,-1.0],[-1.0,0.0]]) # scores [1,root2,root2,-1] in the order they are
    records = [{
        "chunk_id":"c_b"
    },
    {
        "chunk_id":"c_c"
    },
    {
        "chunk_id":"c_a"
    },
    {
        "chunk_id":"c_d"
    }
    ]
    result = exact_cosine_search(query,matrix,records,4) # qvec, matrix ,records
    empty_result = exact_cosine_search(query,matrix,[])
    assert [r["chunk_id"] for r in result] == ["c_b","c_a","c_c","c_d"]
    assert pytest.approx(result[0]["score"])==1
    assert pytest.approx(result[1]["score"])==1/2**0.5
    assert pytest.approx(result[2]["score"])==1/2**0.5
    assert pytest.approx(result[3]["score"])==-1
    assert empty_result==[]

def test_zero_norm():
    query = np.array([0.0,0.0])
    query1 = np.array([1.0,0.0])
    matrix = np.array([[2.0,0.0],[1.0,1.0],[1.0,-1.0],[1.0,0.0]])
    zero_norm_matrix = np.array([[2.0,0.0],[1.0,1.0],[1.0,-1.0],[0.0,0.0]])
    records = [{
        "chunk_id":"c_b"
    },
    {
        "chunk_id":"c_c"
    },
    {
        "chunk_id":"c_a"
    },
    {
        "chunk_id":"c_d"
    }
    ]
    with pytest.raises(ValueError):
        res = exact_cosine_search(query,matrix,records)
    with pytest.raises(ValueError):
        res = exact_cosine_search(query1,zero_norm_matrix,records)    

def test_tenant_and_version_filtering(tmp_path):
    #chunks_heading @embeddings #vector_cache.jsonl
    cache_dir = tmp_path/"embeddings"
    vector_path = cache_dir/"vector_cache.jsonl"
    chunks_path = tmp_path/"chunks_heading.jsonl"
    embeddings = cache_dir/"chunk_embeddings.jsonl"
    chunks = [
        {
            "chunk_id":"c-1",
            "source_id":"s-1",
            "tenant":"acme",
            "version":"v1",
            "text":"SOme larping text"
        },{
              
            "chunk_id":"c-2",
            "source_id":"s-2",
            "tenant":"larp",
            "version":"v2",
            "text":"SOme larping text next cversion"
        }
    ]
    caches = [
        {
            "cache_key":"abc",
            "vector":[0.3]*384
        },{
            "cache_key":"bca",
            "vector":[0.2]*384
        }
    ]
    embeds = [
        {
        "chunk_id":"c-1",
        "source_id":"s-1",
        "document_hash":"ha12",
        "tenant":"acme",
        "version":"v1",
        "cache_key":"abc"
        },{
        "chunk_id":"c-2",
        "source_id":"s-2",
        "document_hash":"ha12",
        "tenant":"larp",
        "version":"v2",
        "cache_key":"abc"
        }
    ]
    cache_dir.mkdir(parents=True,exist_ok=True)
    # vector_path.mkdir(parents=True,exist_ok=True)
    # embeddings.mkdir(parents=True,exist_ok=True)
    chunks_path.write_text("\n".join(json.dumps(c) for c in chunks)+"\n",encoding="utf-8")
    vector_path.write_text("\n".join(json.dumps(c) for c in caches)+"\n",encoding="utf-8")
    embeddings.write_text("\n".join(json.dumps(embed) for embed in embeds)+"\n",encoding="utf-8")
    _,records = load_tenant_slice("larp",embeddings_dir=cache_dir,chunks_path=chunks_path)
    assert len(records)==1 and all(r["tenant"]=="larp" for r in records)
    assert records[0]["version"] == "v2"



def test_end_to_end(tmp_path):
    cache_dir = tmp_path/"embeddings"
    manifest = cache_dir/"embedding_manifest.json"
    chunks_path = tmp_path/"chunks_heading.jsonl"
    vector_path = cache_dir/"vector_cache.jsonl"
    embeddings = cache_dir/"chunk_embeddings.jsonl"
    stub = FakeModel()
    vectors = [ 
         {
            "cache_key":"k1",
            "vector":[1.0,0.0]
        },{
            "cache_key":"k2",
            "vector":[0.0,1.0]
        }
    ]
    chunks = [
        {
            "chunk_id":"c-1",
            "source_id":"s-1",
            "tenant":"acme",
            "version":"v1",
            "text":"SOme larping text"
        },{
              
            "chunk_id":"c-2",
            "source_id":"s-2",
            "tenant":"acme",
            "version":"v2",
            "text":"SOme larping text next cversion"
        }
    ]
    embeds = [
         {
        "chunk_id":"c-1",
        "source_id":"s-1",
        "document_hash":"ha12",
        "tenant":"acme",
        "version":"v1",
        "cache_key":"k1"
        },{
        "chunk_id":"c-2",
        "source_id":"s-2",
        "document_hash":"ha12",
        "tenant":"acme",
        "version":"v2",
        "cache_key":"k2"
        }
    ]
    cache_dir.mkdir(parents=True,exist_ok=True)
    manifest.write_text(json.dumps({"model_id":"fake","normalize":True}))
    vector_path.write_text("\n".join(json.dumps(r) for r in vectors)+"\n",encoding="utf-8")
    chunks_path.write_text("\n".join(json.dumps(r) for r in chunks)+"\n",encoding="utf-8")
    embeddings.write_text("\n".join(json.dumps(e) for e in embeds)+"\n",encoding="utf-8")
    result = search_dense("text query",tenant="acme",k=1,model=stub,embeddings_dir=cache_dir,chunks_path=chunks_path)
    assert  len(result)==1
    assert result[0]["chunk_id"]=="c-1"
    assert result[0]["score"] == pytest.approx(1.0)
    assert result[0]["text"]== "SOme larping text"
    assert stub.calls==[["text query"]]
    assert stub.last_normalize is True