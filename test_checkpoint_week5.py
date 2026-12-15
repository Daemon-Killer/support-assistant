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
    doc = tmp_path/"doc1.md"
    doc.write_text("# Cache\nMARKER-OLD-4017 happens during a cache stampede.\n", encoding="utf-8")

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
    summary ,chunks = run_pipeline(manifest_path,out_dir)
    res1 = search("MARKER-OLD-4017",chunks,"acme_science")
    assert any(r["source_id"]==row["source_id"] for r in res1)
    row["version"] = "v2"
    doc.write_text("# Cache\nMARKER-NEW-9090 happens during a cache stampede.\n", encoding="utf-8")
    manifest_path.write_text(json.dumps(row)+"\n",encoding="utf-8")
    summary1,chunks1 = run_pipeline(manifest_path,out_dir)
    res2 = search("MARKER-NEW-9090",chunks1,"acme_science")
    assert any(r["source_id"]==row["source_id"] for r in res2)
    res3 = search("MARKER-OLD-4017",chunks1,"acme_science")
    assert res3 ==[]
    assert res2[0]["version"]=="v2"
    assert res2[0]["chunk_id"]!=res1[0]["chunk_id"]



def test_delete_removes_source_and_preserves_other_tenant_shared_text(tmp_path):
    doc_a = tmp_path/"doc-a.md"
    doc_b = tmp_path/"doc-b.md"
    doc_a.write_text("# Cache\nMARKER-OLD-4017 happens during a cache stampede.\n", encoding="utf-8")
    doc_b.write_text("# Cache\nMARKER-OLD-4017 happens during a cache stampede.\n", encoding="utf-8")
    rows = [{
        "source_id": "doc-a",
        "tenant": "acme_science",
        "owner": "a",
        "version": "v1",
        "local_path": doc_a.as_posix(),
    },{
            "source_id": "doc-b",
            "tenant": "beta_eng",
            "owner": "a",
            "version": "v1",
            "local_path": doc_b.as_posix(),
        }]
    manifest_path = tmp_path/"manifest.jsonl"
    manifest_path.write_text("\n".join(json.dumps(r) for r in rows)+"\n",encoding="utf-8")
    out_dir = tmp_path/"out"
    summary ,chunks = run_pipeline(manifest_path,out_dir)
    assert summary["deduplicated"] ==1
    res1 = search("MARKER-OLD-4017",chunks,"acme_science")
    res2 = search("MARKER-OLD-4017",chunks,"beta_eng")
    assert res1[0]["source_id"] == "doc-a"
    assert res2[0]["source_id"]=="doc-b"
    #delete doc a
    doc_a.unlink()
    manifest_path.write_text(json.dumps(rows[1])+"\n",encoding="utf-8")
    summary2,chunk2 = run_pipeline(manifest_path,out_dir)
    res3 = search("MARKER-OLD-4017",chunk2,"acme_science")
    res4 = search("MARKER-OLD-4017",chunk2,"beta_eng")
    assert res3 == []
    assert all([c["source_id"]!="doc-a" for c in chunk2])
    assert res4[0]["source_id"]=="doc-b"
        

