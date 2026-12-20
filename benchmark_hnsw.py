from pathlib import Path
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
import psycopg
import os
import json
import time
import numpy as np

load_dotenv()
def create_chunk_hnsw(conn): # what does hnsw even mean?
    with conn.cursor() as cur:# instead of this could we just do conn.cursore().execute() without the with ?
        cur.execute("""
        CREATE INDEX IF NOT EXISTS chunks_embedding_hnsw_idx on chunks using hnsw (embedding vector_cosine_ops)
        with (m=16,ef_construction=64);
        """)
    conn.commit()


def run_route(conn,query_vec:np.ndarray,tenant:str,embedding_version:str,mode:str):
    q = np.asarray(query_vec,dtype=np.float32)
    params = {
        "q":q,
        "tenant":tenant,
        "embedding_version":embedding_version,
        "k":5
    }
    mode_str = ", chunk_id asc" if mode=="default" or mode=="exact" else ""
    order_by = f"(embedding <=> %(q)s) {mode_str}"
    # remind mw how does # work and  what was embedding again it was cosine distance that is why we need 1-x for cosine similarity
    sql = f"""
        select chunk_id,source_id,(1-(embedding<=>%(q)s)) as score 
        from chunks
        where tenant = %(tenant)s and embedding_version=%(embedding_version)s
        order by {order_by}
        limit %(k)s
    """

    with conn.transaction():
        with conn.cursor() as cur:
            if mode=="exact":
                cur.execute("SET LOCAL enable_indexscan=off;") # wtf are all these 
                cur.execute("SET LOCAL enable_bitmapscan=off;")
            elif mode =="hnsw_forced":
                cur.execute("SET LOCAL enable_seqscan=off;")
                cur.execute("SET LOCAL enable_bitmapscan=off;")
                cur.execute("SET LOCAL hnsw.ef_search=40;")
                cur.execute("SET LOCAL enable_sort =off;")
            cur.execute(f"explain (analyze,buffers) {sql}",params)
            plan_text = "\n".join(row[0] for row in cur.fetchall())
            t0 = time.perf_counter()# what is this now 
            cur.execute(sql,params)
            rows = cur.fetchall()
            latency_ms = (time.perf_counter()-t0)*1000
    return [r[0] for r in rows],[r[1] for r in rows],latency_ms,plan_text

def ann_recall_at_5(approx_ids:list[str],exact_ids:list[str])->float:
    return len(set(approx_ids)&set(exact_ids))/5.0

if __name__ == "__main__":
    embed_manifest = Path("corpus/embeddings/embedding_manifest.json")
    ques = []
    with open(Path("eval/retrieval_dev_questions.jsonl")) as f:
        for _,line in enumerate(f,1):
            if not line.strip():
                continue
            q = json.loads(line)
            ques.append(q)
    with open(embed_manifest,"r",encoding="utf-8") as f:
        manifest = json.load(f)
    emb_ver = f"{manifest["model_id"]}@{manifest["model_revision"]}"
    model = SentenceTransformer(manifest["model_id"],device="cpu")
    exact = []
    default = []
    hnsw_forced = []
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        register_vector(conn) # remind me what does this line do 
        create_chunk_hnsw(conn)
        for q in ques:
            q_vec = model.encode([q["query"]],normalize_embeddings=manifest["normalize"],show_progress_bar=False)[0]
            ids,srcs,ms,plan = run_route(conn,q_vec,q["tenant"],emb_ver,"exact")
            ex_ids = ids
            report ={
                "recall":ann_recall_at_5(ids,ex_ids),
                "hit":any(s in q["expected_source_ids"] for s in srcs) if q["answerable"] else None,
                "ms":ms,
                "count":len(ids),
                "plan":plan
            }
            exact.append(report)
            ids,srcs,ms,plan = run_route(conn,q_vec,q["tenant"],emb_ver,"default")
            report ={
                "recall":ann_recall_at_5(ids,ex_ids),
                "hit":any(s in q["expected_source_ids"] for s in srcs) if q["answerable"] else None,
                "ms":ms,
                "count":len(ids),
                "plan":plan
            }
            default.append(report)
            ids,srcs,ms,plan = run_route(conn,q_vec,q["tenant"],emb_ver,"hnsw_forced")
            report ={
                "recall":ann_recall_at_5(ids,ex_ids),
                "hit":any(s in q["expected_source_ids"] for s in srcs) if q["answerable"] else None,
                "ms":ms,
                "count":len(ids),
                "plan":plan
            }
            hnsw_forced.append(report)
        for label,rows in [("exact",exact),("default",default),("hnsw_forced",hnsw_forced)]:
            plan = rows[0]["plan"]
            avg_ms = sum(r["ms"] for r in rows)/len(rows)
            hits = sum(1 for r in rows if r["hit"])
            avg_recall = sum(r["recall"] for r in rows)/len(rows)
            min_count = min(r["count"] for r in rows)
            print(f"label = {label} plan = {plan} avg_recall = {avg_recall} hits = {hits}/{sum(1 for r in rows if r["hit"] is not None)} avg_ms = {avg_ms} min_count={min_count}")
            