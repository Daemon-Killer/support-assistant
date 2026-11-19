from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report
base = Path(__file__).resolve().parent/"data"/"tickets"
split_path = base/"split_manifest.json"
jsonl = base/"tickets.jsonl"
import json
def run_baseline(train_labels,train_texts,dev_texts):
    model = Pipeline([("tfidf",TfidfVectorizer()),("clf",LogisticRegression(max_iter=1000))])
    model.fit(train_texts,train_labels)
    dev_preds = model.predict(dev_texts)
    return dev_preds,model
def import_data():
    invalids = 0
    dev_labels = []
    train_labels = []
    dev_texts = []
    train_texts = []
    dev_ids_ordered = []
    manifest = json.loads(split_path.read_text(encoding="utf-8"))
    train_ids = set(manifest["train"])
    dev_ids = set(manifest["dev"])
    with open(jsonl,"r",encoding="utf-8") as f:
        for line_num,line in enumerate(f,start=1):
            if not line.strip():
                continue
            record = json.loads(line)
            if record["case_type"]=="validation_reject":
                invalids+=1
                continue
            if record["case_id"] in train_ids:
                train_labels.append(record["label"])
                train_texts.append(record["ticket"]["title"])
            if record["case_id"] in dev_ids:
                dev_labels.append(record["label"])
                dev_texts.append(record["ticket"]["title"])
                dev_ids_ordered.append(record["case_id"])
    return train_texts,train_labels,dev_texts,dev_labels,dev_ids_ordered,invalids

def pipeline():
    train_texts,train_labels,dev_texts,dev_labels,dev_ids_ordered,invalids = import_data()
    dev_preds,model = run_baseline(train_texts,train_labels,dev_texts)
    print(f"Excluded cases:{invalids}")
    print(classification_report(dev_labels,dev_preds,zero_division=0))
    output = {
        "excluded":invalids,
        "predictions":[
            {"case_id":cid,"gold":gold,"predicted":pred}
            for cid,gold,pred in zip(dev_ids_ordered,dev_labels,dev_preds)
        ],
        "report":classification_report(dev_labels,dev_preds,zero_division=0,output_dict=True)
    }
    (Path(__file__).resolve().parent/"baseline_dev_report.json").write_text(json.dumps(output,indent=2),encoding="utf-8")
    vec = model.named_steps["tfidf"]
    clf = model.named_steps["clf"]
    words = vec.get_feature_names_out()

    for cid,text,gold,pred in zip(dev_ids_ordered,dev_texts,dev_labels,dev_preds):
        if gold!=pred:
            print(f"\n Miss: {cid} | text={text!r} | gold={gold} | pred={pred}")
            x = vec.transform([text])
            pred_idx = list(clf.classes_).index(pred)
            for idx in x.nonzero()[1]:
                print(f" {words[idx]}: tfidf:{x[0,idx]:.3f}, weight={clf.coef_[pred_idx,idx]:.3f}")
            break

if __name__=="__main__":
    pipeline()