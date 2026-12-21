
from migrate_embeddings import backfill_version, delete_source, search_versioned
import psycopg
from store_pgvector import init_schema
import os
import pytest
import numpy as np
from dotenv import load_dotenv
class FakeModel:
    def encode(self,texts,normalize_embeddings=True,show_progress_bar=False):
        vecs = []
        for t in texts:
            vecs.append(np.array([float(len(t)),float(sum(ord(c) for c in t))]+[0.0]*382))
        return vecs
load_dotenv()
TEST_DB_URL = os.environ.get("TEST_DATABASE_URL","postgresql://postgres@127.0.0.1:5432/support_assistant_test")
# TEST_DB_URL = "postgresql://postgres@127.0.0.1:5432/support_assistant_test"
chunks = [
            
                {
                "chunk_id":"c0",
                "source_id":"s0",
                "tenant":"acme",
                "version":"v1",
                "embedding_version":"emb-v1",
                "document_hash":"abc123",
                "text":"Lorem ipsum",
            },
            {
                "chunk_id":"c1",
                "source_id":"s1",
                "tenant":"beta",
                "version":"v2",
                "embedding_version":"emb-v1",
                "document_hash":"abc125",
                "text":"Lorem ipsum iridum",
            }
        ]
@pytest.fixture #remind me what does a fixture do 
def conn():
    conn = psycopg.connect(TEST_DB_URL)
    init_schema(conn)
    with conn.cursor() as cur:
        cur.execute("DROP TABLE IF EXISTS chunks_v1,chunks_v2")
    conn.commit()
    yield conn #need to know exactly what does yield do 
    conn.close()
def test_backfill_and_tenant_isolation(conn):
    stub = FakeModel()
    count = backfill_version(conn,chunks,"v1",stub)
    acme_res = search_versioned(conn,"Lorem ipsum","acme","v1","v1",stub)
    beta_res = search_versioned(conn,"Lorem ipsum","beta","v1","v1",stub)
    assert [r["chunk_id"] for r in acme_res] == ["c0"]
    assert [r["chunk_id"] for r in beta_res] == ["c1"]
    assert count==2
    
def test_mixed_version_rejected(conn):
    stub = FakeModel()
    
    with pytest.raises(ValueError):
        search_versioned(conn,"Lorem ipsum","acme","v2","v1",stub)
    with pytest.raises(ValueError):
        search_versioned(conn,"Lorem ipsum","acme","v21","v2",stub)
def test_delete_source_removes_chunks(conn):
    stub = FakeModel()
    backfill = backfill_version(conn,chunks,"v1",stub)
    deleted = delete_source(conn,"v1","s0")
    assert deleted ==1
    assert search_versioned(conn,"Lorem ipsum","acme","v1","v1",stub) == []
    assert [r["chunk_id"] for r in search_versioned(conn,"Lorem ipsum","beta","v1","v1",stub)] == ["c1"]

def test_cutover_and_rollback(conn):
    stub = FakeModel()
    backfill_version(conn,chunks,"v1",stub)
    backfill_version(conn,chunks,"v2",stub)
    active = "v1"
    acme_res = search_versioned(conn,"Lorem ipsum","acme",active,active,stub)
    assert [r["chunk_id"] for r in acme_res] == ["c0"]
    active = "v2"
    beta_res = search_versioned(conn,"Lorem IPSUM ","acme",active,active,stub)
    assert beta_res[0]["score"] == pytest.approx(1.0)
    assert [r["chunk_id"] for r in beta_res] == ["c0"]
    active = "v1"
    acme_res = search_versioned(conn,"Lorem ipsum","acme",active,active,stub)
    assert [r["chunk_id"] for r in acme_res] == ["c0"]
