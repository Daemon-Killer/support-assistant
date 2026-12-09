# Held-Out Evaluation Report (Release A)

## Candidate Freeze (Recorded Before Opening `held_out`)

- **Freeze Date:** `2026-12-09`
- **Frozen Commit:** `760d6fa` (prompt, model adapter, validator, and baseline rules unchanged from Day 25)
- **Candidate 1 (Baseline):** `word_rule` (`benchmark.py::word_based_rule` / `predict_one_rule`, fallback = `train` majority label, `unsupported_fields: ["urgency", "ticket_id"]`)
- **Candidate 2 (LLM):** `LLM_V4`
  - **Prompt:** `prompts/v4_structured.txt` (Day 24 `outage` vs `network` tie-breaker)
  - **Model:** `qwen3:1.7b` (`8f68893c685c`) via local Ollama (`http://localhost:11434/api/generate`)
  - **Settings:** `num_ctx=2048`, `temperature=0`, `num_predict=512`, `per_attempt_timeout_s=30.0`, `total_budget_s=60.0`, `max_attempts=3`, `backoff_s=0.15`
- **Preprocessing:** `ticket["title"].strip()`
- **Scoring Rubric & Validator:** `eval/rubric.md` + `output_validator.py::validate_output` (3-layer scoring: `service_outcome`, `automatic_checks`, `human_assessment`)
- **Evaluation Scope (`20` `held_out` cases in `data/tickets/split_manifest.json`):**
  - `17` `classification` cases evaluated head-to-head by both `word_rule` and `LLM_V4`
  - `3` `validation_reject` cases verified separately via `normalizer.py::normalize_ticket`
- **Planned Commands (single run):**
  - `.venv/bin/python evaluate.py --split held_out --mode word_rule`
  - `.venv/bin/python evaluate.py --split held_out --mode "live local"`
  - `.venv/bin/python evaluate.py --check-rejects held_out`

---

## Held-Out Results (Single Unbiased Run · 2026-12-09)

### 1. Classification Comparison (`17` eligible `held_out` cases)

| Candidate | File | Accuracy | Valid JSON Rate | Validation Errors | Unsupported Fields | Latency (min / med / max) |
|---|---|---:|---:|---|---|---|
| **`LLM_V4`** | `eval/runs/held_out_live_local.jsonl` | **0.6471** (`11/17`) | `12/17` (`70.6%`) | `{"syntax": 5}` | `[]` | `3302 / 5504 / 11033 ms` |
| **`word_rule`** | `eval/runs/held_out_word_rule.jsonl` | `0.4118` (`7/17`) | `17/17` | `{}` | `["urgency", "ticket_id"]` | `0.0 ms` |

#### Per-Class Breakdown (`held_out`)
- **`LLM_V4`:** `auth` `3/3` (`F1=1.00`), `network` `3/3` (`F1=1.00`), `storage` `3/3` (`F1=0.8571`), `bug` `1/3` (`F1=0.50`), `outage` `1/5` (`F1=0.3333`).
- **`word_rule`:** `auth` `2/3` (`F1=0.80`), `bug` `3/3` (`F1=0.375`, `fp=10`), `storage` `1/3` (`F1=0.50`), `outage` `1/5` (`F1=0.3333`), `network` `0/3` (`F1=0.00`).

#### `LLM_V4` Failure Rows (`6/17`)
- `c-027` (`outage`): `syntax` error (`7545.64 ms`)
- `c-028` (`outage`): `syntax` error (`7669.43 ms`)
- `c-036` (`outage`): `syntax` error (`8172.39 ms`)
- `c-074` (`bug`): `syntax` error (`10180.77 ms`)
- `c-075` (`bug`): `syntax` error (`11032.60 ms`)
- `c-009` (`outage`): wrong label `storage` (`7891.14 ms`)

### 2. Validation Reject Cases (`3` `held_out` cases)
- `c-008`: rejected (`status not a valid one `)
- `c-090`: rejected (`status not a valid one `)
- `c-091`: rejected (`dict doesnt have a status field`)
- **Result:** `3/3` (`100%`) rejected cleanly.

### Key Takeaway
- On unseen `held_out` families, `word_rule` dropped from `12/17` (`70.6%` on `dev`) to **`7/17` (`41.2%`)** because keyword rules failed to generalize to new phrasing (`0/3` on `network`).
- `LLM_V4` generalized far better on category semantics (`11/12 = 91.7%` when JSON was valid), beating `word_rule` overall (**`11/17 = 64.7%`** vs `7/17 = 41.2%`), **but** `5/17` cases failed JSON `syntax` validation (`num_predict=512` with `qwen3:1.7b` thinking tokens).
- *Note: Per Day 26 rules, these `held_out` results remain frozen and unedited; any fix (such as disabling thinking tokens or raising `num_predict`) must be evaluated on fresh unseen cases.*
