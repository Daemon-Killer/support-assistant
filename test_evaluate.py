import pytest 
from evaluate import aggregate,load_cases
import json
from pathlib import Path

def test_aggregate_reconciles_synthetic_rows(tmp_path):
    rows = [
        {
            "case_id": "t-1",
            "gold_label": "auth",
            "service_outcome": {"status": "ok"},
            "prediction": {"category": "auth"},
            "automatic_checks": {"error_type": None},
        },
        {
            "case_id": "t-2",
            "gold_label": "auth",
            "service_outcome": {"status": "ok"},
            "prediction": {"category": "bug"},
            "automatic_checks": {"error_type": None},
        },
        {
            "case_id": "t-3",
            "gold_label": "outage",
            "service_outcome": {"status": "ok"},
            "prediction": None,
            "automatic_checks": {"error_type": "syntax"},
        },
        {
            "case_id": "t-4",
            "gold_label": "storage",
            "service_outcome": {"status": "timeout_exhausted"},
            "prediction": None,
            "automatic_checks": None,
        },
    ]
    run_file = tmp_path / "run.jsonl"
    run_file.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")

    summary = aggregate(run_file)
    assert summary["total"] == 4
    assert summary["accuracy"] == pytest.approx(0.25)
    assert summary["statuses"] == {"ok": 3, "timeout_exhausted": 1}
    assert summary["validation_errors"] == {"syntax": 1}
    assert summary["per_class"]["auth"]["tp"] == 1
    assert summary["per_class"]["auth"]["fn"] == 1
    assert summary["per_class"]["auth"]["support"] == 2
    assert summary["per_class"]["auth"]["precision"] == 1.0
    assert summary["per_class"]["auth"]["recall"] == 0.5
    assert summary["per_class"]["network"]["support"] == 0
    assert summary["per_class"]["network"]["f1"] == 0.0

def test_aggregate_word_rule_baseline():
    baseline_path = Path(__file__).resolve().parent/"eval"/"runs"/"dev_baseline_word_rule.jsonl"
    agg = aggregate(baseline_path)
    assert agg["total"] ==17
    assert agg["accuracy"] ==pytest.approx(12/17)
    assert agg["unsupported_fields"]==["urgency","ticket_id"]
    assert agg["per_class"]["outage"]["tp"] ==2


def test_load_cases_dev_count():
    assert len(load_cases("dev"))==17