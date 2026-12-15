from chunker import load_tokenizer,build_chunks
from ingest import ingest
tok = load_tokenizer()
import json
from pathlib import Path
from search_lexical import search

def run_pipeline(manifest_path:Path,out_dir:Path):
    summary = ingest(manifest_path=manifest_path,output_dir=out_dir)
    chunks = build_chunks(extracted_path=out_dir/"extracted.jsonl",out_path = out_dir/"chunks_heading.jsonl",
                          tok=tok,
                          )
    return summary,chunks
def test_reingest_is_idempotent(tmp_path):
    doc = tmp_path/"doc1.md"
    doc.write_text("# Cache\nERR-4017 happens during a cache stampede.\n", encoding="utf-8")

    row = {
        "source_id": "doc-1",
        "tenant": "acme_science",
        "owner": "a",
        "version": "v1",
        "local_path": doc.as_posix(),
    }
    manifest_path = tmp_path/"manifest.jsonl"
    manifest_path.write_text(json.dumps(row)+"\n",encoding="utf-8")
    out_dir = tmp_path/"out"

    summary1 ,chunks1 = run_pipeline(manifest_path,out_dir)
    summary2,chunks2 = run_pipeline(manifest_path,out_dir)
    res1 = search("ERR-4017",chunks1,"acme_science")
    res2 = search("ERR-4017",chunks2,"acme_science")
    assert len(res1)>=1
    assert res1==res2
    assert summary1["total"]==summary2["total"]
    assert len(chunks2)==len(chunks1)
    assert [c["chunk_id"] for c in chunks1]== [c["chunk_id"] for c in chunks2]

def test_update_and_version_bump_reaches_search(tmp_path):
    pass

def test_delete_removes_source_and_preserves_other_tenant_shared_text(tmp_path):
    pass
