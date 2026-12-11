import pytest
import json
from ingest import extract_sections,ingest

def test_ingest_handles_corrupt_and_missing(tmp_path):
    good = tmp_path/"good.md"
    good.write_text("Lorem ipsum",encoding="utf-8")
    bad_utf8 = tmp_path /"bad.txt"
    bad_utf8.write_bytes(b"\xff\xfe\x00invalid utf-8")
    missing = tmp_path /"doesntexist.txt"
    rows = [
           {"source_id": "doc-good",    "tenant": "acme_science", "owner": "a", "version": "v1", "local_path": good.as_posix()},
        {"source_id": "doc-corrupt", "tenant": "acme_science", "owner": "a", "version": "v1", "local_path": bad_utf8.as_posix()},
        {"source_id": "doc-missing", "tenant": "beta_eng",     "owner": "b", "version": "v1", "local_path": missing.as_posix()},
    ]
    manifest = tmp_path /"manifest.jsonl"
    manifest.write_text("\n".join(json.dumps(r) for r in rows)+"\n",encoding="utf-8") #why make a new line at the start newline.join()?
    summary = ingest(manifest_path = manifest,output_dir=tmp_path/"out")
    assert summary["total"] ==3
    assert summary["extracted"]==1
    assert summary["failed"]==2
    assert summary["failed"]+summary["deduplicated"]+summary["extracted"]==summary["total"]
    by_id = {r["source_id"]: r for r in summary["records"]} # damn what is this syntax
    assert by_id["doc-corrupt"]["status"]=="failed"
    assert "UnicodeDecodeError" in by_id["doc-corrupt"]["reason"]
    assert by_id["doc-missing"]["status"] == "failed"
    assert "FileNotFoundError" in by_id["doc-missing"]["reason"]

def test_ingest_marks_cross_tenant_duplicate_preserving_ownership(tmp_path):
    file1 = tmp_path /"file1.txt"
    file1.write_text("lorem ipsum",encoding="utf-8")
    file2 = tmp_path /"file2.txt"
    file2.write_text("lorem ipsum",encoding="utf-8")
    rows =[
        {"source_id": "doc-1",    "tenant": "acme_science", "owner": "a", "version": "v1", "local_path": file1.as_posix()},
                {"source_id": "doc-2", "tenant": "beta_eng", "owner": "b", "version": "v1", "local_path": file2.as_posix()},
    ]
    manifest = tmp_path/"manifest.jsonl"
    manifest.write_text("\n".join(json.dumps(r) for r in rows) + "\n",encoding="utf-8")
    summary = ingest(manifest_path = manifest,output_dir = tmp_path/"out")
    assert summary["total"]==2
    assert summary["deduplicated"]==1
    by_id = {r["source_id"]:r for r in summary["records"]}
    extracted_path = tmp_path/"out"/"extracted.jsonl"
    extracted_rows = [
        json.loads(line) for line in extracted_path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    ex_by_id = {r["source_id"]:r for r in extracted_rows}
    assert by_id["doc-2"]["duplicate_of"] =="doc-1"
    assert ex_by_id["doc-1"]["owner"] == "a"
    assert ex_by_id["doc-1"]["tenant"] == "acme_science"
    assert ex_by_id["doc-2"]["owner"] == "b"
    assert ex_by_id["doc-2"]["tenant"] == "beta_eng"


def test_extract_sections_strips_boilerplate_and_keeps_repeated_headings():
    raw = (
         "== Part A ==\n"
        "=== Limits ===\n"
        "First limit.\n"
        "== Part B ==\n"
        "=== Limits ===\n"
        "Second limit.\n"
        "== References ==\n"
        "Should be stripped.\n"
    )
    sections = extract_sections(raw)
    assert [s["heading_path"] for s in sections ] == [["Part A","Limits"],["Part B","Limits"]]
    assert all("Should be stripped." not in s["text"] for s in sections)
