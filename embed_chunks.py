from pathlib import Path
import json
import hashlib
from huggingface_hub import try_to_load_from_cache
from sentence_transformers import SentenceTransformer
def make_cache_key(text:str,config:dict)->str:
    text_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    payload = {
        "text_hash":text_hash,
        "config":config,
    }
    cache_keys = json.dumps(payload,sort_keys=True)
    return hashlib.sha256(cache_keys.encode("utf-8")).hexdigest() #the embedding vector only changes when the text or the model settings change

def embed_chunks(chunks_path:Path=Path("corpus/chunks_heading.jsonl"),manifest_path:Path=Path("corpus/manifest.jsonl"),cache_dir:Path=Path("corpus/embeddings")
                 ,model=None,model_id:str = "sentence-transformers/all-MiniLM-L6-v2",normalize:bool=True,batch_size:int=32):
    if model is None:
        model = SentenceTransformer(model_id,device="cpu") # is already present then no need to reload the model
    cached = try_to_load_from_cache(model_id,"config.json")
    model_revision  = Path(cached).parent.name if isinstance(cached,str) else "unknown"
    cache_hits = 0
    cache_misses = {}
    config = {
        "model_id":model_id,
        "model_revision":model_revision,
        "normalize":normalize,
        "max_seq_length":model.max_seq_length
    }
    lookup = {}
    with open(manifest_path,"r",encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            lookup[row["source_id"]] = row["sha256"]
    all_chunks = []
    with open(chunks_path,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,1):
            if not line.strip():
                continue

            row = json.loads(line)
            all_chunks.append(row)
    vector_cache = {}
    if (cache_dir/"vector_cache.jsonl").exists():
        with open(cache_dir/"vector_cache.jsonl","r",encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                row = json.loads(line)
                vector_cache[row["cache_key"]]=row["vector"]

    chunk_keys = []
    for chunk in all_chunks:
            key = make_cache_key(chunk["text"],config)
            chunk_keys.append(key)
            if key in vector_cache or key in cache_misses: # why are misses also counted as hits ??? because if a key is in cache misses and encountered again it is a duplicate chunk
                cache_hits+=1
            else:
                cache_misses[key] =chunk["text"]
    if cache_misses:
        miss_keys = list(cache_misses.keys())
        miss_texts = list(cache_misses.values())
        vecs = model.encode(
            miss_texts,
            batch_size=batch_size,
            normalize_embeddings=normalize,
            show_progress_bar=False
        )
        for miss_key ,vec in zip(miss_keys,vecs):
            vector_cache[miss_key]=vec.tolist() # what tolist mean here is the whole 384 size vector

    cache_dir.mkdir(parents=True,exist_ok=True)
    with open(cache_dir/"vector_cache.jsonl","w",encoding="utf-8") as f:
        for k,val in vector_cache.items():
            row = {"cache_key":k,"vector":val}
            f.write(json.dumps(row)+"\n") # why do we need write and json.dumps isnt json.dumps sufficient
    # for (k,v) in vector_cache.items():
    #     json.dumps(row)
    with open(cache_dir/"chunk_embeddings.jsonl","w",encoding="utf-8") as f:
        for item,k in zip(all_chunks,chunk_keys):
            row = {"chunk_id":item["chunk_id"],"source_id":item["source_id"],"document_hash":lookup[item["source_id"]],"tenant":item["tenant"],"version":item["version"],"cache_key":k}
            f.write(json.dumps(row)+"\n")
    document_hashes = {chunk["source_id"]:lookup[chunk["source_id"]] for chunk in all_chunks}
    manifest = {"model_id":model_id,
                "model_revision":model_revision,
                "splitter_settings":all_chunks[0]["splitter_settings"] if all_chunks else None,
                "dimensions":model.get_embedding_dimension(),
                "max_seq_length":model.max_seq_length,
                "normalize":normalize,
                "tokenizer":type(model.tokenizer).__name__,
                "cache_hits":cache_hits,
                "unique_vectors_cached":len(vector_cache),
                "chunker_strategy":all_chunks[0]["strategy"] if all_chunks else None,
                "total_chunks":len(all_chunks),
                "computed":len(cache_misses),      
                "document_hashes":document_hashes    
                }
    with open(cache_dir/"embedding_manifest.json","w",encoding="utf-8") as f:
        json.dump(manifest,f,indent=2)
    return manifest
    