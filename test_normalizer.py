import pytest
from normalizer import normalize_ticket
@pytest.fixture
def sample_ticket():
    return {
        "id":"T-01",
        "status":" OPEN ",
        "title": " Login fails "
    }


def test_tickets(sample_ticket):
    original = dict(sample_ticket)
    result = normalize_ticket(sample_ticket)
    assert result == {
        "id":"T-01",
        "status":"open",
        "title":"Login fails"
    } 
    assert original==sample_ticket
def test_missing_status():
    raw ={
        "id":"T-01",
        # "status":" OPEN ",
        "title": " Login fails "
    }
    with pytest.raises(ValueError):normalize_ticket(raw)

def test_none_status():
    raw = {
        "id":"T-01",
        "status":None,
        "title": " Login fails "
    }
    with pytest.raises(ValueError):normalize_ticket(raw)