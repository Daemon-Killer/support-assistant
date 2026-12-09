from output_validator import validate_output
import output_validator
import pytest
def test_valid_ticket_with_id():
    res = validate_output('{"category":"bug","urgency":"low","ticket_id":"c-011"}',"Ticket: c-011: Login fails")
    assert res.ok is True
    assert res.data is not None
    assert res.data.ticket_id == "c-011"

def test_invented_id_rejected():
    res = validate_output('{"category":"bug","urgency":"low","ticket_id":"c-011"}',"Login fails")
    assert res.ok is False
    assert res.error_type == "source_evidence"

def test_valid_ticket_null_id():
    res = validate_output('{"category":"bug","urgency":"low","ticket_id":null}',"Login fails")
    assert res.ok is True
    assert res.data is not None

def test_invalid_ticket():
    res = validate_output('{"category":"bug","u',"Ticket: c-011: Login fails")
    assert res.ok is False
    assert res.error_type == "syntax"
@pytest.mark.parametrize(
    "bad_json",
    [
        '{"category":"performance","urgency":"low","ticket_id":null}',
        '{"category":"bug","urgency":"low","ticket_id":null,"illegal_field":"randomValue"}'
    ],
)
def test_unexpected_category_and_extra_field(bad_json):
    res = validate_output(bad_json,"Network timeout")
    assert res.ok is False
    assert res.error_type=="schema"

def test_empty_ticket_id_rejected():
    res = validate_output('{"category":"bug","ticket_id":"","urgency":"low"}',"login fails")
    assert res.ok is False
    assert res.error_type =="source_evidence"