from model_adapter import generate_reply
from pathlib import Path
import json
from dataclasses import asdict
from cost_estimate import AttemptTokens,estimate_cost
prompt_v4 = Path(__file__).resolve().parent / "prompts"/"v4_structured.txt"
prompt_v1 = Path(__file__).resolve().parent/"prompts"/"v1_vague.txt"
prompt_v4 = prompt_v4.read_text(encoding="utf-8").format(title="Bug T-19: checkout fails")
prompt_v1 = prompt_v1.read_text(encoding="utf-8").format(title="Bug T-19: checkout fails")
def measure_call():
    calls = [
        ("v4",prompt_v4,128),
        ("v4_repeat",prompt_v4,128),
        ("v1_capped",prompt_v1,8)
    ]
    rows = []
    attempts = []

    for label,prompt_txt,cap in calls:
        res = generate_reply(prompt_txt,'live local',num_predict=cap)
        rows.append({
            "run":label,
            "model":res.model,
            "settings":res.settings,
            "elapsed_ms":res.elapsed_ms,
            "input_tokens":res.input_tokens,
            "output_tokens":res.output_tokens,
            "done_reason":res.done_reason,
            "tokens_missing":res.tokens_missing,
            "truncated":res.truncated,
            "text":res.text,
            "ok":res.ok
        })
        attempts.append(AttemptTokens(res.input_tokens,res.output_tokens))
    cost = estimate_cost(attempts,input_rate_per_m=0.5,output_rate_per_m=1.5)
    report = {"runs":rows,"cost_estimate":asdict(cost)}
    Path("day19_measurements.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    measure_call()
