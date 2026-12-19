from pathlib import Path
import os
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
import numpy as np
import json

load_dotenv()
def init_schema(conn,table_name:str="chunks"):


    with conn.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS chunks (
            chunk_id TEXT PRIMARY KEY,
            source_id TEXT NOT NULL,
            tenant TEXT NOT NULL,
            version TEXT NOT NULL,
            embedding_version TEXT NOT NULL,
            document_hash TEXT NOT NULL,
            text TEXT NOT NULL,
            embedding vector(384) NOT NULL
            )
            """
        )
        #create a regular b treee index on filter columns
        cur.execute(
            """
            CREATE INDEX IF NOT EXISTS
            tenant_owner 
            ON chunks(tenant,embedding_version,version)
            """
        )
    conn.commit() # does this mean this for that atomicity stuff to rollback this whole operation and stuff
    register_vector(conn)


def upsert_chunks(conn,rows:list[dict],embedding_version:str):
    sql = """
        INSERT INTO chunks (chunk_id,source_id,tenant,version,embedding_version,document_hash,text,embedding)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        on CONFLICT (chunk_id) DO UPDATE SET
        source_id = EXCLUDED.source_id,
        tenant = EXCLUDED.tenant,
        version = EXCLUDED.version,
        embedding_version = EXCLUDED.embedding_version,
        document_hash = EXCLUDED.document_hash,
        text = EXCLUDED.text,
        embedding = EXCLUDED.embedding
    """

    params = [
        (r["chunk_id"],r["source_id"],r["tenant"],r["version"],embedding_version,r["document_hash"],r["text"],np.asarray(r["embedding"],dtype=np.float32)) for r in rows
    ]
    with conn.cursor() as cur: # wtf is conn.cursore() and executemany does what
        cur.executemany(sql,params)
    conn.commit()

def search_pgvector(conn,query_vec:np.ndarray,tenant:str,embedding_version:str,k:int=5,version:str|None=None,table_name:str="chunks")->list[dict]:
    # q = query_vec.astype(np.float32)
    where = "tenant = %(tenant)s and embedding_version=%(embedding_version)s"
    params = {"q":np.asarray(query_vec,dtype=np.float32),"tenant":tenant,"embedding_version":embedding_version,"k":k
    }
    if version is not None:
        where+= " and version = %(version)s"
        params["version"] = version
    sql = f"""
    select chunk_id,source_id,tenant,version,embedding_version,document_hash,text,(1-(embedding<=>%(q)s)) as score
    from chunks
    where {where}
    order by (embedding <=> %(q)s) asc , chunk_id asc
    limit %(k)s
    """
    with conn.cursor() as cur:
        cur.execute(sql,params)
        rows = cur.fetchall()
    result = []
    for r in rows:
        row  = {
            "chunk_id":r[0],
            "source_id":r[1],
            "tenant":r[2],
            "version":r[3],
            "embedding_version":r[4],
            "document_hash":r[5],
            "text":r[6],
            "score":float(r[7])
        }
        result.append(row)
    return result
def load_and_index_corpus(conn,embeddings_dir:Path=Path("corpus/embeddings"),chunks_path:Path = Path("corpus/chunks_heading.jsonl")):
    manifest_path = embeddings_dir/"embedding_manifest.json"
    with open(manifest_path,"r",encoding="utf-8") as f:
        manifest  = json.load(f) # why not loads
    vector_path = embeddings_dir/"vector_cache.jsonl"
    chunk_embeddings = embeddings_dir/"chunk_embeddings.jsonl"
    vector_by_key = {}
    text_by_chunk_id = {}
    rows = []
    embedding_version = f"{manifest["model_id"]}@{manifest["model_revision"]}"
    with open(chunks_path,"r",encoding="utf-8") as f:
        for _,line in enumerate(f,1):
            if not line.strip():
                continue
            record = json.loads(line)
            text_by_chunk_id[record["chunk_id"]] = record["text"]
    with open(vector_path,"r",encoding="utf-8") as f:
        for _,line in enumerate(f,1):
            if not line.strip():
                continue
            row = json.loads(line)
            vector_by_key[row["cache_key"]] = row["vector"]
    with open(chunk_embeddings,"r",encoding="utf-8") as f:
            for _,line in enumerate(f,1):
                if not line.strip():
                    continue
                row = json.loads(line)
                res = {
                    **row,
                    "text":text_by_chunk_id[row["chunk_id"]],
                    "embedding":vector_by_key[row["cache_key"]]
                }
                rows.append(res)
    init_schema(conn)
    upsert_chunks(conn,rows,embedding_version)
    return (len(rows),embedding_version)
if __name__ == "__main__":

    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        load_and_index_corpus(conn)
        # init_schema(conn)