from collections import Counter
from output_validator import validate_output
from model_adapter import generate_reply
import json
from pathlib import Path
root = Path(__file__).resolve().parent / "data"/"tickets"
manifest_path = root / "split_manifest.json"
file_path = root/"tickets.jsonl"
prompt_path = Path(__file__).resolve().parent/"prompts"
fixture_path = Path(__file__).resolve().parent/"fixtures"/"day20_classify.json"
def load_cases(split:str)->list[dict]:
    manifest = json.loads(manifest_path.read_text("utf-8"))
    dev_ids = set(manifest[split])
    dev_tickets = []
    try:
        with open(file_path,"r",encoding="utf-8") as f:
            for line_num,line in enumerate(f,start=1):
                if not line.strip():
                    continue
                row = json.loads(line)
                if row["case_id"] in dev_ids and row["case_type"]=="classification":
                    dev_tickets.append(row)
    except OSError as err:
        print(f"error reading file :{err}")
    return dev_tickets
def evaluate(split:str="dev",mode:str="live local"):
    dev_tickets = load_cases(split)
    out_path = Path(__file__).resolve().parent / "eval" / "runs" / f"{split}_{mode.replace(' ', '_')}.jsonl"
    out_path.parent.mkdir(parents=True,exist_ok=True)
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
    rows = [json.loads(line) for line in open(jsonl_path,encoding="utf-8") as f: if line.strip()]
    statuses = Counter(r["service_outcome"]["status"] for r in rows)
    exact = sum(1 for r in rows if (r["prediction"] or {}).get("category")==r["gold_label"])
    return {"total":len(rows),"statuses":dict(statuses),"accuracy":exact/len(rows) if rows else 0.0}
    