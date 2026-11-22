import json
from pathlib import Path
from benchmark import train_majority_baseline, word_based_rule, predict_one_rule
from train_baseline import import_data, run_baseline
def test_identical_dev_ids_and_lengths():
    train_texts,train_labels,dev_texts,dev_labels,dev_ids_ordered,invalids = import_data()
    majority_preds = train_majority_baseline(train_labels,dev_ids_ordered)
    word_preds = word_based_rule(dev_texts,majority_preds[0])
    base_preds,_ = run_baseline(train_texts,train_labels,dev_texts)
    assert len(majority_preds)==len(word_preds)==len(base_preds)==len(dev_ids_ordered)==len(dev_labels)
def test_majority_tie_breaks_is_deterministic():
    majority_preds = train_majority_baseline(["network","outage","outage","network","bug"],["d1","d2","d3"])
    assert majority_preds[0]=="network"
def test_word_rule_case():
    assert predict_one_rule("LOGIN failed","bug") == "auth" and predict_one_rule("misc error test","bug")=="bug"
def test_invalid_inputs_excluded():
    train_texts,train_labels,dev_texts,dev_labels,dev_ids_ordered,invalids = import_data()
    base = Path(__file__).resolve().parent/"data"/"tickets"
    split_path = base/"split_manifest.json"
    reject_ids = set()
    jsonl = base/"tickets.jsonl"
    with open(jsonl,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,start=1):
            if not line.strip():
                continue
            record = json.loads(line)
            case_id = record["case_id"]
            if record["case_type"] =="validation_reject":
                reject_ids.add(case_id)
    assert invalids>0 and reject_ids.isdisjoint(dev_ids_ordered)
def test_no_family_leakage_across_splits():
    base = Path(__file__).resolve().parent/"data"/"tickets"
    split_path = base/"split_manifest.json"
    id_to_family = {}
    jsonl = base/"tickets.jsonl"
    manifest = json.loads(split_path.read_text(encoding="utf-8"))
    with open(jsonl,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,start=1):
            if not line.strip():
                continue
            record = json.loads(line)
            id_to_family[record["case_id"]] = record["family_id"]
    train_fams = {id_to_family[cid] for cid in manifest["train"]}
    dev_fams = {id_to_family[cid] for cid in manifest["dev"]}
    heldout_fams = {id_to_family[cid] for cid in manifest["held_out"]}
    assert train_fams.isdisjoint(dev_fams) and train_fams.isdisjoint(heldout_fams) and heldout_fams.isdisjoint(dev_fams)
        