# Support Assistant — Release A

A FastAPI ticket-normalization and classification service comparing a deterministic keyword baseline (`word_rule`) against a local LLM (`qwen3:1.7b` via Ollama) with typed schema validation, bounded retries/timeouts, and reproducible per-case evaluation.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

For live local inference, install [Ollama](https://docs.ollama.com/quickstart) and pull the local model:

```bash
ollama pull qwen3:1.7b
```

No API keys or secrets are required or committed; optional `MODEL_NAME` env var defaults to `qwen3:1.7b`.

## Demo & Verification Commands

Run the offline test suite (`45 passed` excluding `checkpoint/`):

```bash
.venv/bin/pytest -q --ignore=checkpoint
```

Start the API and call `POST /tickets/classify` (either `"fixture"` or `"live local"`):

```bash
.venv/bin/uvicorn api:app --reload
```

Recompute evaluation metrics from saved JSONL rows without calling Ollama:

```bash
.venv/bin/python evaluate.py --aggregate eval/runs/held_out_live_local.jsonl
.venv/bin/python evaluate.py --aggregate eval/runs/held_out_word_rule.jsonl
```

## Evaluation Results

All classification splits use a family-safe `60 / 20 / 20` split (`data/tickets/split_manifest.json`) with `3` `validation_reject` cases per eval split evaluated separately by `normalizer.py`.

### Development Split (`17` classification cases)

| Candidate | Accuracy | Validation Errors | Unsupported Fields | Notes |
|---|---:|---|---|---|
| `LLM_V4` (before Day 24) | `13/17` (`0.7647`) | `{"syntax": 1}` | `[]` | `eval/runs/dev_live_local_before_day24.jsonl` |
| `LLM_V4` (after Day 24) | **`15/17` (`0.8824`)** | `{}` | `[]` | `eval/runs/dev_live_local.jsonl` |
| `word_rule` | `12/17` (`0.7059`) | `{}` | `["urgency", "ticket_id"]` | `eval/runs/dev_baseline_word_rule.jsonl` |
| `ml` (TF-IDF + LR) | `4/17` (`0.2353`) | `{}` | `["urgency", "ticket_id"]` | `eval/runs/dev_baseline_ml.jsonl` |
| `majority` | `3/17` (`0.1765`) | `{}` | `["urgency", "ticket_id"]` | `eval/runs/dev_baseline_majority.jsonl` |

Repeated 3-trial stability check on 10 frozen `dev` IDs (`30` attempts, `eval/runs/day25_3trials_live_local.jsonl`): `LLM_V4` scored `21/30` (`70.0%` end-to-end, `21/23 = 91.3%` completed-valid, `4.7–62.3s` including 2 cold-start timeouts) vs `word_rule` `8/10` (`80.0%`, `<1 ms`, `0` variation).

### Held-Out Split (Single Unbiased Run · `2026-12-09`)

Full freeze record and case-level breakdown: [eval/held_out_report.md](eval/held_out_report.md).

| Candidate | Accuracy (`17` cls) | Validation Errors | Unsupported Fields | Latency (min / med / max) |
|---|---:|---|---|---|
| `LLM_V4` | **`11/17` (`0.6471`)** | `{"syntax": 5}` | `[]` | `3302 / 5504 / 11033 ms` |
| `word_rule` | `7/17` (`0.4118`) | `{}` | `["urgency", "ticket_id"]` | `0.0 ms` |

- `validation_reject` (`3` held-out cases `c-008`, `c-090`, `c-091`): **`3/3` (`100%`)** rejected by `normalizer.py`.

## Failure Handling & Architecture

- **Input validation (`422`):** Empty/whitespace `title` or invalid schema rejected before calling the model (`api.py`, `normalizer.py`).
- **Bounded retries & timeouts (`504` / `502`):** `model_adapter.py` enforces `per_attempt_timeout_s`, `total_budget_s`, `max_attempts`, bounded `backoff_s`, and `is_cancelled` propagation.
- **Fail-fast output validation (`502`):** `output_validator.py` enforces `json.loads` (`syntax`), `TicketOutput` Pydantic `Literal` + `extra="forbid"` (`schema`), and `ticket_id` grounding (`source_evidence`).
- **Explicit source labeling:** Every API and eval response labels `source_mode` (`"live local"`, `"fixture"`, or `"baseline"`).

## Hardware & Environment

- Local model: `qwen3:1.7b` (`8f68893c685c`, `1.4 GB`) on local Ollama (`num_ctx=2048`, `temperature=0`, `num_predict=512`).
- Tested on macOS (`Python 3.14.4`) and Windows (`i5-13450HX`, `15.7 GB` RAM).

## Limitations

- **JSON syntax failures under `qwen3:1.7b` thinking budget:** `5/17` held-out cases produced empty or truncated JSON (`syntax` errors), reducing end-to-end accuracy from `11/12` (`91.7%` when valid) to `11/17` (`64.7%`).
- **Latency:** `3.3–11.0s` per live ticket (up to `62.3s` on cold start) vs `<1 ms` for `word_rule`.
- **Scope:** Single-turn synthetic ticket classification only; no document retrieval (RAG), tool execution, or multi-tenant auth yet (planned for Weeks 5–12).

## Job-Ad Mapping

See [eval/job_ads_mapping.md](eval/job_ads_mapping.md) for five real job postings mapped to Release A artifacts and honest gaps.

## Gate A Verdicts

### Engineering Checks
- `test_api.py::test_injected_timeout` verifies a simulated `httpx.ReadTimeout` exhausts the bounded retry limit (`attempts=3`) and returns HTTP `504` with `error_type="timeout_exhausted"`.
- `test_api.py::test_classify_malformed_model_json` verifies malformed model output returns HTTP `502` with `error_type="syntax"` without retrying.
- `test_api.py::test_classify_outage_bounded` verifies a simulated `httpx.ConnectError` stops at `attempts=3` and returns HTTP `502` with `error_type="http_or_network_error"`.
- `test_output_validator.py::test_empty_ticket_id_rejected` (added Day 27 after the frozen Day 26 `held_out` commit `27ffef2`) verifies empty/whitespace `ticket_id` values are rejected (`error_type="source_evidence"`). Full post-fix regression suite: `.venv/bin/pytest -q --ignore=checkpoint` → `45 passed`.

### Live Model Results & Release Verdict
- On the frozen `17`-case `held_out` classification split (commit `27ffef2`), `LLM_V4` scored **`11/17` (`0.6471`)** vs `word_rule` **`7/17` (`0.4118`)** (`validation_reject` `3/3` rejected by `normalizer.py`).
- **Failed case trace (`c-027`, gold `outage`):** `service_outcome.status="ok"` (`7545.64 ms`), `raw_output=""` (thinking tokens exhausted `num_predict=512`), `prediction=None`, `automatic_checks.syntax_ok=False` (`error_type="syntax"`), kept in the `17`-case denominator. (`c-009` also returned valid JSON predicting `"storage"` instead of `"outage"`.)
- **Release Decision:** Ship **`LLM_V4`** as the primary classifier because it generalizes better to unseen phrasing (`64.7%` vs `41.2%` on `held_out`, `91.7%` when JSON is valid) and extracts `urgency` + grounded `ticket_id`, paired with **`word_rule`** as an explicitly labeled fallback under timeouts or heavy load.
