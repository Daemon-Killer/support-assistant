from numpy import  float32
from search_dense import exact_cosine_search
from store_pgvector import init_schema, upsert_chunks, search_pgvector
import numpy as np
import psycopg
import pytest
TEST_DB_URL = "postgresql://postgres@127.0.0.1:5432/support_assistant_test"
def _vec(x:float,y:float,dim:int=384)->list[float]:
    return [x,y]+[0.0]*(dim-2)

@pytest.fixture #remind me what does a fixture do 
def db_conn():
    conn = psycopg.connect(TEST_DB_URL)
    init_schema(conn)
    with conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE chunks")
    conn.commit()
    yield conn #need to know exactly what does yield do 
    conn.close()
def test_tenant_and_version_isolation(db_conn):
    chunks = [
        
            {
            "chunk_id":"c0",
            "source_id":"s0",
            "tenant":"acme",
            "version":"v1",
            "embedding_version":"emb-v1",
            "document_hash":"abc123",
            "text":"Lorem ipsum",
            "embedding":_vec(1.0,0.0)
        },
        {
            "chunk_id":"c1",
            "source_id":"s1",
            "tenant":"beta",
            "version":"v1",
            "embedding_version":"emb-v1",
            "document_hash":"abc125",
            "text":"Lorem ipsum iridum",
            "embedding":_vec(1.0,1.0)
        },
        {
            "chunk_id":"c4",
            "source_id":"s4",
            "tenant":"acme",
            "version":"v2",
            "embedding_version":"emb-v1", # is this line even read or is upsert chunks adding the embed version 
            "document_hash":"abc1223",
            "text":"Lorem ipsum gon",
            "embedding":_vec(1.0,0.0)
        }

    ]
    upsert_chunks(db_conn,chunks,"emb-v1")
    q = np.array(_vec(1.0,0.0),dtype=np.float32)
    hits = search_pgvector(db_conn,q,tenant="acme",embedding_version="emb-v1",k=5,version="v1")
    assert [h["chunk_id"] for h in hits]==["c0"]
    beta_hits = search_pgvector(db_conn,q,tenant="beta",embedding_version="emb-v1",k=5,version="v1")
    assert [h["chunk_id"] for h in beta_hits] == ["c1"]
def test_zero_eligible_documents(db_conn):
    chunks = [
        
            {
            "chunk_id":"c0",
            "source_id":"s0",
            "tenant":"acme",
            "version":"v1",
            "embedding_version":"emb-v1",
            "document_hash":"abc123",
            "text":"Lorem ipsum",
            "embedding":_vec(1.0,0.0)
        },
    ]
    upsert_chunks(db_conn,chunks,"emb-v1")
    q = np.array(_vec(1.0,0.0),dtype=np.float32) # this is simulate a cosine of the search query we would pass into the model right and right now it is defined to match exactly what the q vec returns to get clear matches
    hits = search_pgvector(db_conn,q,tenant="beta_eng",embedding_version="emb-v1",k=5,version="v1")
    hits2 = search_pgvector(db_conn,q,tenant="acme",embedding_version="emb-v1",k=5,version="v200")
    assert [h["chunk_id"] for h in hits] == []
    assert [h["chunk_id"] for h in hits2] == []

def test_matches_exact_cosine_search(db_conn):
    chunks = [
        
            {
            "chunk_id":"c0",
            "source_id":"s0",
            "tenant":"acme",
            "version":"v1",
            "embedding_version":"emb-v1",
            "document_hash":"abc123",
            "text":"Lorem ipsum",
            "embedding":_vec(1.0,0.0)
        },
        {
            "chunk_id":"c1",
            "source_id":"s1",
            "tenant":"acme",
            "version":"v1",
            "embedding_version":"emb-v1",
            "document_hash":"abc125",
            "text":"Lorem ipsum iridum",
            "embedding":_vec(1.0,1.0)
        },
        {
            "chunk_id":"c4",
            "source_id":"s4",
            "tenant":"acme",
            "version":"v1", # why does even the version need to stay the same
            "embedding_version":"emb-v1", # is this line even read or is upsert chunks adding the embed version 
            "document_hash":"abc1223",
            "text":"Lorem ipsum gon",
            "embedding":_vec(1.0,-1.0)
        }

    ]
    upsert_chunks(db_conn,chunks,"test-emb-v1")
    q = np.array(_vec(1.0,0.0),dtype=np.float32)
    vector = search_pgvector(db_conn,q,tenant="acme",embedding_version="test-emb-v1",k=5,version="v1")
    mat = np.array([c["embedding"] for c in chunks],dtype=float32) # the shape looks like [[1,0,0,0,0,...],[1,1,0,0,...],[1,-1]]
    cosine = exact_cosine_search(q,mat,chunks)
    assert len(vector) == len(cosine) ==3
    for v,c in zip(vector,cosine):
        assert v["chunk_id"] == c["chunk_id"]
        assert pytest.approx(c["score"],abs=1e-5) == v["score"] # 1ex means 10 pow x or the euler num power 
