from normalizer import normalize_ticket
import pytest
from import_tickets import import_tickets
from unittest.mock import patch
from fastapi.testclient import TestClient
from api import app
client = TestClient(app)
def test_api_valid():
    response = client.post("/tickets/normalize",
    json={
  "id": "T-01",
        "status": " OPEN ",
        "title": " Test "
    })
    assert response.status_code ==200
    assert response.json()=={
  "id": "T-01",
        "status": "open",
        "title": "Test"
    }
    
def test_api_invalid():
    response = client.post("/tickets/normalize",
    json={
        "status": " OPEN ",
        "title": " Missing Id "
    })
    assert response.status_code==422
@pytest.fixture
def sample_ticket():
    return {
        "id":"T-01",
        "status":" OPEN ",
        "title": " Test "
    }
def test_happy_path(sample_ticket):
    original = dict(sample_ticket)
    result  = normalize_ticket(sample_ticket)
    assert result=={
        "id":"T-01",
        "status":"open",
        "title":"Test"
    }

@pytest.mark.parametrize("invalid_ticket",[
    {"status":"open","title":"Missing ID"}
])
def test_invalid_tickets(invalid_ticket):
    with pytest.raises(ValueError):
        normalize_ticket(invalid_ticket)

def test_duplicate_ids(tmp_path):
    test_file = tmp_path/"test.jsonl"
    content =  (
    '{"id": "T-01", "status": "open", "title": "Good first"}\n'
        '{"id": "T-01", "status": "closed", "title": "Good second"}\n'
    )
    test_file.write_text(content,encoding="utf-8")
    accepted,rejected = import_tickets(str(test_file))
    assert accepted==["T-01"]
    assert rejected ==1

def test_read_failure():
    with patch("builtins.open",side_effect=OSError("Disk failure")):
        accepted,rejected = import_tickets("thisNamedoesnotmatterasitisnotgoingtoberead")
        assert accepted==[]
        assert rejected ==0