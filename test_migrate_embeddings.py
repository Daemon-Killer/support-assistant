
from migrate_embeddings import backfill_version, delete_source, search_versioned
import psycopg
from store_pgvector import init_schema
import pytest
import numpy as np
class FakeModel:
    def encode(self,texts,normalize_embeddings=True,show_progress_bar=False):
        vecs = []
        for t in texts:
            vecs.append(np.array([float(len(t),float(sum(ord(c) for c in t)))]+[0.0]*382))
        return vecs
TEST_DB_URL = "postgresql://postgres@127.0.0.1:5432/support_assistant_test"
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
        }
    ]
def test_mixed_version_rejected(conn):
    pass
def test_delete_source_removes_chunks(conn):
    pass

def test_cutover_and_rollback(conn):
    pass