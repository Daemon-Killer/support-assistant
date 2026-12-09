from collections import Counter
import argparse
import json
from pathlib import Path

from benchmark import predict_one_rule, train_majority_baseline
from model_adapter import generate_reply
from normalizer import normalize_ticket
from output_validator import validate_output
import argparse
root = Path(__file__).resolve().parent / "data"/"tickets"
manifest_path = root / "split_manifest.json"
file_path = root/"tickets.jsonl"
prompt_path = Path(__file__).resolve().parent/"prompts"
fixture_path = Path(__file__).resolve().parent/"fixtures"/"day20_classify.json"
categories = ["auth","outage","storage","bug","network"]
def load_cases(split:str, case_type:str="classification")->list[dict]:
    manifest = json.loads(manifest_path.read_text("utf-8"))
    dev_ids = set(manifest[split])
    dev_tickets = []
    try:
        with open(file_path,"r",encoding="utf-8") as f:
            for line_num,line in enumerate(f,start=1):
                if not line.strip():
                    continue
                row = json.loads(line)
                if row["case_id"] in dev_ids and row["case_type"]==case_type:
                    dev_tickets.append(row)
    except OSError as err:
        print(f"error reading file :{err}")
    return dev_tickets


def check_validation_rejects(split:str="held_out")->dict:
    rejects = load_cases(split, case_type="validation_reject")
    rejected = 0
    details = []
    for row in rejects:
        try:
            normalize_ticket(row["ticket"])
            details.append({"case_id": row["case_id"], "rejected": False, "error": None})
        except (ValueError, TypeError) as err:
            rejected += 1
            details.append({"case_id": row["case_id"], "rejected": True, "error": str(err)})
    return {"split": split, "total": len(rejects), "rejected": rejected, "details": details}


def evaluate(split:str="dev",mode:str="live local"):
    dev_tickets = load_cases(split)
    out_path = Path(__file__).resolve().parent / "eval" / "runs" / f"{split}_{mode.replace(' ', '_')}.jsonl"
    out_path.parent.mkdir(parents=True,exist_ok=True)
    if mode == "word_rule":
        train_labels = [r["label"] for r in load_cases("train")]
        fallback = train_majority_baseline(train_labels, dev_tickets)[0]
        with open(out_path, "w", encoding="utf-8") as f:
            for ticket in dev_tickets:
                title = ticket["ticket"]["title"].strip()
                pred = predict_one_rule(title, fallback)
                record = {
                    "case_id": ticket["case_id"],
                    "candidate": "baseline_word_rule",
                    "split": split,
                    "source_mode": "baseline",
                    "prompt_version": None,
                    "model": "baseline_word_rule",
                    "settings": {},
                    "gold_label": ticket["label"],
                    "service_outcome": {"attempts": 1, "elapsed_ms": 0.0, "error": None, "status": "ok"},
                    "raw_output": pred,
                    "prediction": {"category": pred, "urgency": None, "ticket_id": None},
                    "automatic_checks": {
                        "syntax_ok": True,
                        "schema_ok": True,
                        "category_member_ok": True,
                        "urgency_member_ok": None,
                        "ticket_id_grounded_ok": None,
                        "category_exact_match": pred == ticket["label"],
                        "error_type": None,
                    },
                    "unsupported_fields": ["urgency", "ticket_id"],
                }
                f.write(json.dumps(record) + "\n")
        return out_path
    prompt_template = (prompt_path/"v4_structured.txt").read_text(encoding="utf-8")
    with open(out_path,"w",encoding="utf-8") as f:
        for ticket in dev_tickets:
            title = ticket["ticket"]["title"].strip()
            prompt_txt = prompt_template.format(title=title)
            res = generate_reply(prompt=prompt_txt,fixture_path=fixture_path,mode=mode,num_predict=512)
            if res.ok:
                val = validate_output(res.text or "",title,known_ids=None)
            else:
                val = None
            status="ok" if res.ok else res.error_type
            if val is None:
                automatic_checks = None
            else:
                syntax_ok = (val.error_type!="syntax") if val is not None else False
                schema_ok = None if not syntax_ok else (val.error_type!="schema")
                urgency_member_ok = schema_ok 
                category_member_ok = schema_ok 
                category_exact_match = schema_ok and val.data is not None and val.data.category==ticket["label"]
                ticket_grounded_ok = None if not schema_ok else (val.error_type!="source_evidence")
            record = {"case_id":ticket["case_id"],"candidate":"LLM_V4","split":split,"source_mode":res.mode,
                    "prompt_version":'v4_structured',"model":res.model,"settings":res.settings,"gold_label":ticket["label"],
                    "service_outcome":{"attempts":res.attempts,"elapsed_ms":res.elapsed_ms,
                    "error":res.error,"status":status},"raw_output":res.text,"prediction":val.data.model_dump()
                    if (val and val.ok) else None ,"automatic_checks":None if val is None else {
                        "syntax_ok":syntax_ok,
                        "schema_ok":schema_ok,
                        "category_member_ok":category_member_ok,
                        "urgency_member_ok":urgency_member_ok,
                        "ticket_id_grounded_ok":ticket_grounded_ok,
                        "category_exact_match":category_exact_match,
                        "error_type":val.error_type
                    }}
            f.write(json.dumps(record)+"\n")
    return out_path

def aggregate(jsonl_path):
    # rows = [json.loads(line) for line in with open(jsonl_path,encoding="utf-8") as f: if line.strip()]
    per_class = {}
    with open(jsonl_path,encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    statuses = Counter(r["service_outcome"]["status"] for r in rows)
    validation_errors = Counter(r["automatic_checks"]["error_type"] for r in rows if r["automatic_checks"] is not None and r["automatic_checks"]["error_type"] is not None)
    for cat in categories:
        # gold = r["gold_label"]
        # pred = (r["prediction"] or {}).get("category")
        tp = sum(1 for r in rows if r["gold_label"]==cat and (r["prediction"] or {}).get("category")==cat)
        fp = sum(1 for r in rows if r["gold_label"]!=cat and (r["prediction"] or {}).get("category")==cat)
        fn = sum(1 for r in rows if r["gold_label"]==cat and (r["prediction"] or {}).get("category")!=cat)
        support = tp+fn
        precision = tp/(tp+fp) if tp+fp>0 else 0.0
        recall = tp/(tp+fn) if tp+fn>0 else 0.0
        f1 = 2*tp/(2*tp+fp+fn) if 2*tp+fn+fp>0 else 0.0
        per_class[cat] = {"tp":tp,"fp":fp,"fn":fn,"support":round(support,4),"precision":round(precision,4),"f1":round(f1,4),"recall":round(recall,4)}           
            
    exact = sum(1 for r in rows if (r["prediction"] or {}).get("category")==r["gold_label"])
    return {"total":len(rows),"statuses":dict(statuses),"accuracy":exact/len(rows) if rows else 0.0,"validation_errors":dict(validation_errors),"per_class":per_class,"unsupported_fields":rows[0].get("unsupported_fields",[]) if rows else []}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--split",default="dev")
    parser.add_argument("--mode",default="live local")
    parser.add_argument("--aggregate",default=None)
    parser.add_argument("--check-rejects",default=None)
    args = parser.parse_args()

    if args.check_rejects:
        print(json.dumps(check_validation_rejects(args.check_rejects),indent=2))
    elif args.aggregate:
        print(json.dumps(aggregate(args.aggregate),indent=2))
    else:
        out_path = evaluate(args.split,args.mode)
        print(f"Saved: {out_path}")
        print(json.dumps(aggregate(out_path),indent=2))
