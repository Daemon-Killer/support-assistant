import os
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
load_dotenv()
def init_schema(conn,table_name:str="chunks"):


    with conn.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS chunks (
            chunk_id, TEXT PRIMARY KEY,
            source_id TEXT NOT NULL,
            tenant TEXT NOT NULL,
            version TEXT NOT NULL
            embedding_version TEXT NOT NULL,
            document_hash TEXT NOT NULL,
            text TEXT NOT NULL,
            embedding_vector(384) NOT NULL
            )
            """
        )
        #create a regular b treee index on filter columns
        cur.execute(
            """
            CREATE INDEX IF NOT EXISTS
            tenant_owner 
            ON chunks(tenant)
            """
        )
        conn.commit() # does this mean this for that atomicity stuff to rollback this whole operation and stuff
        register_vector(conn)
        with psycopg.connect(os.environ["url"]) as conn:
            init_schema(conn)
    


def upsert_chunks(conn,rows:list[dict],embedding_version:str):
    pass

def search_pgvector(conn,query_vec:np.ndarray,tenant:str,embedding_version:str,k:int=5,version:str|None=None,table_name:str="chunks")->list[dict]:
    pass

def load_and_index_corpus():
    pass