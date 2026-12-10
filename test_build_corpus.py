import json
from pathlib import Path
import pytest
from build_corpus import verify , fingerprint
manifest_path = Path("corpus/manifest.jsonl")
required_keys = {"source_id","origin","license","owner","tenant","version","local_path","sha256"}
def test_manifest_valid():
    verify()
    ids = set()
    tenants = set()
    rows = []
    with open(manifest_path,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,1):
            if not line.strip():
                continue
            row = json.loads(line)
            assert required_keys.issubset(row.keys())
            rows.append(row)
            ids.add(row["source_id"])
            tenants.add(row["tenant"])
    assert 30<= len(rows) <= 60
    assert len(rows) == len(ids)
    assert tenants =={"acme_science","beta_eng"}

def test_verify_detects_hash_mismatch(tmp_path):
    doc = tmp_path / "doc.txt"
    doc.write_text("original text",encoding="utf-8")
    row = {
        "source_id":"test-doc",
        "local_path":doc.as_posix(),
        "sha256":fingerprint(doc)
    }
    tmp_manifest = tmp_path / "manifest.jsonl"
    tmp_manifest.write_text(json.dumps(row) +"\n",encoding="utf-8")
    doc.write_text("tampered text",encoding="utf-8")
    with pytest.raises(ValueError,match="hash_mismatch"):
        verify(tmp_manifest)
    
def test_verify_detects_missing_file(tmp_path): #tmp path means a built in fixture wheree this is a temporary folder
    missing_doc = tmp_path / "missing.txt"
    row = {
        "source_id":"test-missing",
        "local_path":missing_doc.as_posix(),
        "sha256":"randomstring"
    }
    tmp_manifest = tmp_path / "manifest.jsonl"
    tmp_manifest.write_text(json.dumps(row)+"\n",encoding="utf-8")
    with pytest.raises(ValueError,match="missing"):
        verify(tmp_manifest)