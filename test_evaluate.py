import pytest 
from evaluate import aggregate,load_cases
import json
from pathlib import Path

def test_aggregate_reconciles_synthetic_rows(tmp_path):
    rows = [
        {
            "case_id": "t-1",
            "gold_label": "network",
            "service_outcome": {"status": "ok"},
            "prediction": {"category": "network"},
            "automatic_checks": {"error_type": None},
        },
        {
            "case_id": "t-2",
            "gold_label": "outage",
            "service_outcome": {"status": "ok"},
            "prediction": {"category": "network"},
            "automatic_checks": {"error_type": None},
        },
        {
            "case_id": "t-3",
            "gold_label": "bug",
            "service_outcome": {"status": "ok"},
            "prediction": {"category": "bug"},
            "automatic_checks": {"error_type": None},
        },
        {
            "case_id": "t-4",
            "gold_label": "auth",
            "service_outcome": {"status": "ok"},
            "prediction": None,
            "automatic_checks": {"error_type": "source_evidence"},
        },
        {
            "case_id": "t-5",
            "gold_label": "bug",
            "service_outcome": {"status": "http_or_network_error"},
            "prediction": None,
            "automatic_checks": None,
        },
    ]
    # TODO: write rows to tmp_path / "run.jsonl", call aggregate(...), and assert totals & metrics
    file_path = tmp_path / "run.jsonl"
    file_path.write_text("\n".join(json.dumps(r) for r in rows),encoding="utf-8")
    summary = aggregate(file_path)
    assert summary["total"] ==5
    assert summary["accuracy"] == pytest.approx(0.4)
    assert summary["statuses"] == {"ok":4,"http_or_network_error":1}
    assert summary["validation_errors"] == {"source_evidence":1}

def test_aggregate_word_rule_baseline():
    baseline_path = Path(__file__).resolve().parent/"eval"/"runs"/"dev_baseline_word_rule.jsonl"
    agg = aggregate(baseline_path)
    assert agg["total"] ==17
    assert agg["accuracy"] ==pytest.approx(12/17)
    assert agg["unsupported_fields"]==["urgency","ticket_id"]
    assert agg["per_class"]["outage"]["tp"] ==2


def test_load_cases_dev_count():
    assert len(load_cases("dev"))==17