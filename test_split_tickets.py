from split_tickets import verify_manifest
from split_tickets import split_tickets
import json
from pathlib import Path
import pytest
import copy
base = Path(__file__).resolve().parent
file_path = base/"data"/"tickets"/"tickets.jsonl"
manifest_path = base/"data"/"tickets"/"split_manifest.json"
def test_tick():
    ticket_dict = split_tickets(file_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    summary = verify_manifest(ticket_dict,manifest)
    assert summary["train"] == {"classification":51,"validation_reject":9}
    assert summary["dev"] == {"classification":17,"validation_reject":3}
    assert summary["held_out"] == {"classification":17,"validation_reject":3}
    bad  = copy.deepcopy(manifest)
    bad["train"][0],bad["dev"][0] = bad["dev"][0],bad["train"][0]
    with pytest.raises(ValueError):
        verify_manifest(ticket_dict,bad)

