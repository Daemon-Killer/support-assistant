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
    fallback = train_majority_baseline(train_labels,dev_ids_ordered)[0]
    ans = []
    for txt in dev_texts:
        ans.append(predict_one_rule(txt,fallback))
    return ans

if __name__ == "__main__":
    train_texts, train_labels, dev_texts, dev_labels, dev_ids_ordered, invalids = import_data()
    majority_preds = train_majority_baseline(train_labels,dev_ids_ordered)
    word_preds = word_based_rule(dev_texts,majority_preds[0])
    ml_preds,_ = run_baseline(train_texts,train_labels,dev_texts)