import pytest
from import_tickets import import_tickets
from unittest.mock import patch
def test_good_line_after_bad_line(tmp_path):
    test_file = tmp_path/"mixed.jsonl"
    content = (
    '{"id": "T-01", "status": "open", "title": "Good first"}\n'
        '{"broken json line\n'
        '{"id": "T-02", "status": "closed", "title": "Good second"}\n'
    )
    test_file.write_text(content,encoding="utf-8")
    accepted ,rejected = import_tickets(str(test_file))
    assert accepted == ["T-01","T-02"]
    assert rejected ==1

def test_duplicate_ids(tmp_path):
    test_file = tmp_path / "duplicates.jsonl"
    content = (
        '{"id": "T-01", "status": "open", "title": "Good first"}\n'
        '{"id": "T-01", "status": "open", "title": "Duplicate one"}\n'
        '{"id": "T-01", "status": "closed", "title": "Duplicate two"}\n'
    )
    test_file.write_text(content, encoding="utf-8")
    accepted, rejected = import_tickets(str(test_file))
    assert accepted == ["T-01"]
    assert rejected == 2

def test_file_read_failure_mock():
    with patch("builtins.open",side_effect=OSError("Disk failure")):
        accepted,rejected = import_tickets("dummy_path.jsonl")
        assert rejected == 0
        assert accepted == []

