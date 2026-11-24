from model_adapter import generate_reply
import json
from pathlib import Path
manifest_path = Path(__file__).resolve().parent / "data"/"tickets"/"split_manifest.json"
file_path = Path(__file__).resolve().parent /"data"/"tickets"/"tickets.jsonl"
prompt_path = Path(__file__).resolve().parent/"prompts"
templates = {
    "v1":(prompt_path/"v1_vague.txt").read_text(encoding="utf-8"),
    "v2":(prompt_path/"v2_definitions.txt").read_text(encoding="utf-8"),
    "v3":(prompt_path/"v3_few_shot.txt").read_text(encoding="utf-8")
}
def load_tickets():
    dev_tickets = []
    manifest = json.loads(manifest_path.read_text("utf-8"))
    dev_ids = set(manifest["dev"])
    try:
        with open(file_path,"r",encoding="utf-8") as f:
            for line_num,line in enumerate(f,start=1):
                if not line.strip():
                    continue
                row = json.loads(line)
                if row["case_id"] not in dev_ids:
                    continue
                if row["case_type"]=="classification":
                    dev_tickets.append(row)
    except OSError as err:
        print(f"Error reading file: {err}")
    return dev_tickets

def select_ten_tickets(tickets):
    filtered_tickets = []
    count = {}
    for ticket in tickets:
        if len(filtered_tickets)==10:
            break
        label = ticket["label"]
        if count.get(label,0)>= 2:
            continue
        count[label] = count.get(label,0)+1
        filtered_tickets.append(ticket)

    return filtered_tickets

def run_comparison():
    tickets = select_ten_tickets(load_tickets())
    categories = ["auth","bug","outage","storage","network"]
    results = []
    for ticket in tickets:
        for version,template in templates.items():
            prompt_txt = template.format(title=ticket["ticket"]["title"].strip())
            resp = generate_reply(prompt_txt,"live local")
            if resp.ok and resp.text:
                pred = resp.text.strip().lower()
                if pred in categories:
                    error = None
                    correct = (pred==ticket["label"])
                else:
                    correct = False
                    pred = None
                    error = "invalid_output"
            else:
                pred = None
                correct = False
                error  = resp.error or "empty_response"
            result = {"case_id":ticket["case_id"],"prompt_version":version,"mode":resp.mode,"expected":ticket["label"],"predicted":pred,"output":resp.text,"correct":correct,"error":error}
            results.append(result)
    return results

if __name__ == "__main__":
    results = run_comparison()
    report_path = Path(__file__).resolve().parent/"prompt_comparison_report.json"
    report_path.write_text(json.dumps(results,indent=2),encoding="utf-8")
    for version in ("v1","v2","v3"):
        rows  = [r for r in results if r["prompt_version"]==version]
        total = len(rows)
        print(sum(1 for r in rows if r["correct"])/10)
        print(sum(1 for r in rows if r["error"])/10)

