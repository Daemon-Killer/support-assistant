from markdown_it.rules_block import table
from pgvector.psycopg import register_vector
import numpy as np

from psycopg import sql
embedding_configs = {
    "v1":{"table":"chunks_v1","model_id":"sentence-transformers/all-MiniLM-L6-v2",
    "normalize":True,"preprocess":"raw","dimensions":384},
    "v2":{"table":"chunks_v2","model_id":"sentence-transformers/all-MiniLM-L6-v2","normalize":True,"preprocess":"lowercase_strip","dimensions":384}
}


def assert_compatible(query_version,collection_version):
    if query_version not in embedding_configs or collection_version not in embedding_configs:
        raise ValueError(f"Unknown versoin: {query_version} or {collection_version}")
    if query_version!=collection_version:
        raise ValueError(f"versions not same query={query_version} collection={collection_version}")

def init_versioned_table(conn,ver:str):
    table  = embedding_configs[ver]["table"]
    dims = embedding_configs[ver]["dimensions"] # remember two n length vector dimensions dont mean they are comparable 
    stmt = sql.SQL("""
    CREATE TABLE IF NOT EXISTS {table} (
    chunk_id text primary key,
    source_id text not null,
    tenant text not null,
    version text not null,
    text text not null,
    embedding vector({dims}) not null
    );
    """).format(
        table = sql.Identifier(table), # wtfdoes this mean
        dims = sql.Literal(dims)
    )

    with conn.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        cur.execute(stmt)
    conn.commit()
    register_vector(conn) # used by psycopg as it doesnt understand numpy array or postgeres vector(384) here 
def preprocess_text(text,rule):
    if rule=="raw":
        return text
    elif rule=="lowercase_strip":
        return text.strip().lower()
    else:
        raise ValueError("Unsupported rule")
def backfill_version(conn,chunks,ver,model):
    init_versioned_table(conn,ver)
    cfg = embedding_configs[ver]
    preprocessed_texts = []
    for chunk in chunks:
        txt = preprocess_text(chunk["text"],cfg["preprocess"])
        preprocessed_texts.append(txt)
    vecs = model.encode(preprocessed_texts,normalize_embeddings=cfg["normalize"],show_progress_bar=False)
    stmt = sql.SQL("""
                INSERT INTO {table} (chunk_id,source_id,tenant,version,text,embedding) values 
                (%s,%s,%s,%s,%s,%s) on conflict (chunk_id) do update set
                source_id = EXCLUDED.source_id,
                tenant = EXCLUDED.tenant,
                version = EXCLUDED.version,
                text = EXCLUDED.text,
                embedding = EXCLUDED.embedding
    
    """
    ).format(table = sql.Identifier(cfg["table"]))
    params = []
    for chunk ,vec in zip(chunks,vecs):
        params.append((chunk["chunk_id"],chunk["source_id"],chunk["tenant"],chunk["version"],chunk["text"],np.asarray(vec,dtype=np.float32)))

    with conn.cursor() as cur:
        cur.executemany(stmt,params)
    conn.commit()
    return len(chunks)
def delete_source(conn,ver,source_id)->int:
    table = embedding_configs[ver]["table"]
    stmt = sql.SQL("DELETE FROM {table} where source_id= %s;").format(table=sql.Identifier(table))
    with conn.cursor() as cur:
        cur.execute(stmt,(source_id,))# now whats this source_id seems to be passed in %s but wtf is that after , 
        deleted = cur.rowcount # huh?
    conn.commit()
    return deleted

def search_versioned(conn,query_text,tenant,query_version,collection_version,model,k=5):
    assert_compatible(query_version,collection_version)
    cfg = embedding_configs[collection_version]
    query_text = preprocess_text(query_text,cfg["preprocess"])
    vecs = model.encode([query_text],normalize_embeddings = cfg["normalize"],show_progress_bar=False)
    q  = np.asarray(vecs[0],dtype=np.float32)
    stmt = sql.SQL("""
            select chunk_id ,source_id,tenant,version,text,(1-(embedding <=> %(q)s)) as score from {table} where
            tenant = %(tenant)s order by (embedding <=> %(q)s) asc,
            chunk_id asc limit %(k)s
    """).format(
        table = sql.Identifier(cfg["table"])
    )
    with conn.cursor() as cur:
        cur.execute(stmt,{"q":q,"tenant":tenant,"k":k})
        rows = cur.fetchall()
    result = []
    for r in rows:
        row  = {
            "chunk_id":r[0],
            "source_id":r[1],
            "tenant":r[2],
            "version":r[3],
            "text":r[4],
            "score":float(r[5])
        }
        result.append(row)
    return result