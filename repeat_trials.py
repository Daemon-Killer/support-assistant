from pathlib import Path
from evaluate import load_cases,prompt_path
from output_validator import validate_output
from model_adapter import generate_reply
import json
frozen_dev_ids = ["c-011", "c-013", "c-071", "c-073", "c-054", "c-056", "c-025", "c-026", "c-007", "c-039"]

def trials():
    subset = []
    v4_prompt = (prompt_path/"v4_structured.txt").read_text(encoding="utf-8")
    dev_tickets = load_cases("dev")
    for ticket in dev_tickets:
        if ticket["case_id"] in frozen_dev_ids:
            subset.append(ticket)
    out_path = Path(__file__).resolve().parent/"eval"/"runs"/"day25_3trials_live_local.jsonl"
    out_path.parent.mkdir(parents=True,exist_ok=True)
    with open(out_path,"w",encoding="utf-8") as f:
        for trial in (1,2,3):
            for ticket in subset:
                title = ticket["ticket"]["title"].strip()
                prompt_txt = v4_prompt.format(title=title)
                res = generate_reply(prompt_txt,mode='live local',num_predict=512)
                val  = validate_output(res.text or "",title,known_ids=None) if res.ok else None
                status = "ok" if res.ok else res.error_type
                pred = val.data.model_dump() if (val and val.ok) else None 
                syntax_ok = (val.error_type!="syntax") if val is not None else False
                schema_ok = None if not syntax_ok else (val.error_type!="schema")
                urgency_member_ok = schema_ok
                category_member_ok = schema_ok
                category_exact_match = schema_ok and val.data is not None and val.data.category==ticket["label"]
                ticket_grounded_ok = None if not schema_ok else (val.error_type!="source_evidence")
                record = {"trial":trial,"case_id":ticket["case_id"],"gold_label":ticket["label"],
                         "service_outcome":{"status":status,"elapsed_ms":res.elapsed_ms,"attempts":res.attempts,"error":res.error},"raw_output":res.text,"prediction":pred,
                         "automatic_checks":None if val is None else {
                            "schema_ok":schema_ok,
                         "syntax_ok":syntax_ok,
                         "category_member_ok":category_member_ok,
                         "category_exact_match":category_exact_match,
                         "ticket_grounded_ok":ticket_grounded_ok,
                         "urgency_member_ok":urgency_member_ok,
                         "error_type":val.error_type
                         }}
                f.write(json.dumps(record)+"\n")
    return out_path




if __name__ == "__main__":
   ans =  trials()

            
        
