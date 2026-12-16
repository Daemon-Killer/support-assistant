from embed_chunks import embed_chunks
from pathlib import Path
import numpy as np
import json

class FakeModel:
    def __init__(self,dim:int=3):
        self.max_seq_length = 256
        self.dim = dim
        self.tokenizer = object()
        self.calls = []
    def get_embedding_dimension(self):
        return self.dim
    def encode(self,texts,batch_size=32,normalize_embeddings=True,show_progress_bar=False):
        self.calls.append(list(texts))
        vectors = []
        for t in texts:
            k = list([0.0]*self.dim)
            k[0] = float(len(t))
            if self.dim>1:
                k[1] = float(sum(ord(c) for c in t))
                # arr.append(float(sum(ord(c) for c in t)))
            vectors.append(k)
        return np.array(vectors,dtype=float)
def write_jsonl(path:Path,rows:list[dict]):
    with open(path,"w",encoding="utf-8") as f:
        for row in rows:
        # for k,val in vector_cache.items():
            # row = {"cache_key":k,"vector":val}
            f.write(json.dumps(row)+"\n")
def read_jsonl(path:Path):
    rows = []
    with open(path,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,1):
            if not line.strip():
                continue
            record = json.loads(line)
            rows.append(record)
    return rows
def test_cold_run(tmp_path):
    chunks_path = tmp_path/"chunks_heading.jsonl"
    manifest_path = tmp_path/"manifest.jsonl"
    cache_dir = tmp_path /"embeddings"
    rows = [{
        "source_id":"doc-1",
        "chunk_id":"c1",
        "tenant":"beta_eng",
        "version":"v1",
        "text":"A quick brown fox jumps",
        "strategy":"IDK",
        "splitter_settings":"idk",
    },
    {
        "source_id":"doc-1",
        "chunk_id":"c2",
        "tenant":"beta_eng",
        "version":"v1",
        "text":"A quick brown fox leaps",
        "strategy":"IDK",
        "splitter_settings":"idk",
    }]
    manifest_rows = [{
        "source_id":"doc-1",
        "sha256":"ab12"
    },{
        "source_id":"doc-2",
        "sha256":"ab134"
    }]
    write_jsonl(manifest_path,manifest_rows)
    write_jsonl(chunks_path,rows)
    stub = FakeModel()
    manifest = embed_chunks(chunks_path,manifest_path,cache_dir,model=stub)
    assert manifest["computed"] ==2
    assert manifest["cache_hits"] ==0
    assert manifest["total_chunks"]==2

def test_warm_run_reuses_the_cache(tmp_path):
    chunks_path = tmp_path/"chunks_heading.jsonl"
    manifest_path = tmp_path/"manifest.jsonl"
    cache_dir = tmp_path /"embeddings"
    rows = [{
        "source_id":"doc-1",
        "chunk_id":"c1",
        "tenant":"beta_eng",
        "version":"v1",
        "text":"A quick brown fox jumps",
        "strategy":"IDK",
        "splitter_settings":"idk",
    },
    {
        "source_id":"doc-1",
        "chunk_id":"c2",
        "tenant":"beta_eng",
        "version":"v1",
        "text":"A quick brown fox leaps",
        "strategy":"IDK",
        "splitter_settings":"idk",
    }]
    manifest_rows = [{
        "source_id":"doc-1",
        "sha256":"ab12"
    },{
        "source_id":"doc-2",
        "sha256":"ab134"
    }]
    write_jsonl(manifest_path,manifest_rows)
    write_jsonl(chunks_path,rows)
    stub = FakeModel()
    manifest = embed_chunks(chunks_path,manifest_path,cache_dir,model=stub)
    stub.calls = []
    manifest = embed_chunks(chunks_path,manifest_path,cache_dir,model=stub)
    assert manifest["computed"] ==0
    assert manifest["cache_hits"] ==2
    assert stub.calls==[]

def test_single_recomputation(tmp_path):
    chunks_path = tmp_path/"chunks_heading.jsonl"
    manifest_path = tmp_path/"manifest.jsonl"
    cache_dir = tmp_path /"embeddings"
    rows = [{
        "source_id":"doc-1",
        "chunk_id":"c1",
        "tenant":"beta_eng",
        "version":"v1",
        "text":"A quick brown fox jumps",
        "strategy":"IDK",
        "splitter_settings":"idk",
    },
    {
        "source_id":"doc-1",
        "chunk_id":"c2",
        "tenant":"beta_eng",
        "version":"v1",
        "text":"A quick brown fox leaps",
        "strategy":"IDK",
        "splitter_settings":"idk",
    }]
    manifest_rows = [{
        "source_id":"doc-1",
        "sha256":"ab12"
    },{
        "source_id":"doc-2",
        "sha256":"ab134"
    }]
    write_jsonl(manifest_path,manifest_rows)
    write_jsonl(chunks_path,rows)
    stub = FakeModel()
    manifest = embed_chunks(chunks_path,manifest_path,cache_dir,model=stub)
    before = read_jsonl(cache_dir/"chunk_embeddings.jsonl")
    rows[1]["text"] = "Text mutation to something else "
    write_jsonl(chunks_path,rows)
    stub.calls = []
    manifest = embed_chunks(chunks_path,manifest_path,cache_dir,model=stub)
    after = read_jsonl(cache_dir/"chunk_embeddings.jsonl")
    assert manifest["computed"]==1
    assert manifest["cache_hits"]==1
    assert stub.calls == [["Text mutation to something else "]]
    assert after[1]["cache_key"]!=before[1]["cache_key"]
    assert after[0]["cache_key"]==before[0]["cache_key"]
    


def test_config_change_invalidates_cache_key(tmp_path):
    chunks_path = tmp_path/"chunks_heading.jsonl"
    manifest_path = tmp_path/"manifest.jsonl"
    cache_dir = tmp_path /"embeddings"
    rows = [{
        "source_id":"doc-1",
        "chunk_id":"c1",
        "tenant":"beta_eng",
        "version":"v1",
        "text":"A quick brown fox jumps",
        "strategy":"IDK",
        "splitter_settings":"idk",
    },
    {
        "source_id":"doc-1",
        "chunk_id":"c2",
        "tenant":"beta_eng",
        "version":"v1",
        "text":"A quick brown fox leaps",
        "strategy":"IDK",
        "splitter_settings":"idk",
    }]
    manifest_rows = [{
        "source_id":"doc-1",
        "sha256":"ab12"
    },{
        "source_id":"doc-2",
        "sha256":"ab134"
    }]
    write_jsonl(manifest_path,manifest_rows)
    write_jsonl(chunks_path,rows)
    stub = FakeModel()
    manifest = embed_chunks(chunks_path,manifest_path,cache_dir,model=stub,normalize=True)
    cache_keys_before = read_jsonl(cache_dir/"chunk_embeddings.jsonl")
    stub.calls = []
    manifest = embed_chunks(chunks_path,manifest_path,cache_dir,model=stub,normalize=False)
    cache_keys_after = read_jsonl(cache_dir/"chunk_embeddings.jsonl")
    assert manifest["computed"]==2
    assert cache_keys_after!=cache_keys_before
    assert manifest["cache_hits"] ==0



def test_tenant_isolation_in_metadata_mapping(tmp_path):
    chunks_path = tmp_path/"chunks_heading.jsonl"
    manifest_path = tmp_path/"manifest.jsonl"
    cache_dir = tmp_path /"embeddings"
    rows = [{
        "source_id":"doc-1",
        "chunk_id":"c1",
        "tenant":"beta_eng",
        "version":"v1",
        "text":"A quick brown fox jumps",
        "strategy":"IDK",
        "splitter_settings":"idk",
    },
    {
        "source_id":"doc-2",
        "chunk_id":"c2",
        "tenant":"acme_science",
        "version":"v2",
        "text":"A quick brown fox jumps",
        "strategy":"IDK",
        "splitter_settings":"idk",
    }]
    manifest_rows = [{
        "source_id":"doc-1",
        "sha256":"ab12"
    },{
        "source_id":"doc-2",
        "sha256":"ab134"
    }]
    write_jsonl(manifest_path,manifest_rows)
    write_jsonl(chunks_path,rows)
    stub = FakeModel()
    manifest = embed_chunks(chunks_path,manifest_path,cache_dir,model=stub)
    chunk_rows = read_jsonl(cache_dir/"chunk_embeddings.jsonl")
    assert manifest["unique_vectors_cached"] ==1
    assert len(stub.calls[0])==1
    assert len(chunk_rows)==2
    assert chunk_rows[0]["cache_key"]==chunk_rows[1]["cache_key"]
    assert chunk_rows[0]["tenant"] !=chunk_rows[1]["tenant"]
    assert chunk_rows[0]["version"] !=chunk_rows[1]["version"]
    assert chunk_rows[0]["document_hash"] !=chunk_rows[1]["document_hash"]
    
    