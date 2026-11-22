from pydantic._internal._generate_schema import wrap_default
from doctest import OutputChecker
from sklearn.metrics import classification_report
from train_baseline import run_baseline
import train_baseline
from collections import Counter
from train_baseline import import_data
import json
from pathlib import Path
base = Path(__file__).resolve().parent/"data"/"tickets"
ticket_path = base/"tickets.jsonl"

def predict_one_rule(text,fallback):
    t =text.lower()
    if "login" in t or "password" in t:
        return "auth"
    elif "outage" in t or "refused" in t or "capacity" in t:
        return "outage"
    elif "build" in t or "fails" in t :
        return "bug"
    elif "file" in t or "export" in t or "upload" in t:
        return "storage"
    elif "webhook" in t or "timeout" in t:
        return "network"
    else:
        return fallback

def train_majority_baseline(train_labels,dev_ids_ordered):
    counts = Counter(train_labels)
    majority_label = min(counts.items(),key = lambda item:(-item[1],item[0]))[0]
    majority_preds = [majority_label]*len(dev_ids_ordered)
    return majority_preds

def word_based_rule(dev_texts,fallback):
    ans = []
    for txt in dev_texts:
        ans.append(predict_one_rule(txt,fallback))
    return ans

if __name__ == "__main__":
    train_texts, train_labels, dev_texts, dev_labels, dev_ids_ordered, invalids = import_data()
    majority_preds = train_majority_baseline(train_labels,dev_ids_ordered)
    word_preds = word_based_rule(dev_texts,majority_preds[0])
    ml_preds,_ = run_baseline(train_texts,train_labels,dev_texts)
    methods = {
        "majority":majority_preds,
        "word_rule":word_preds,
        "ml":[str(p) for p in ml_preds]
    }
    reports = {}
    for name,preds in methods.items():
        print(f"\n=== {name} ===")
        print(classification_report(dev_labels,preds,zero_division=0))
        reports[name] = classification_report(
            dev_labels,preds,zero_division=0,output_dict=True
        )
    output = {
        "excluded":invalids,
        "predictions":[
            {
                "case_id":cid,
                "gold":gold,
                "majority":maj,
                "word_rule":rule,
                "ml":str(ml)
            }
            for cid,gold,maj,rule,ml in zip(
                dev_ids_ordered,dev_labels,majority_preds,word_preds,ml_preds
            )
        ],
        "reports":reports
    }
    out_path = Path(__file__).resolve().parent / "benchmark_dev_report.json"
    out_path.write_text(json.dumps(output,indent=2),encoding="utf-8")