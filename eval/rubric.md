# Ticket Classifier Evaluation Rubric (Gate A)

This rubric defines how every evaluation attempt in `support-assistant` is scored—separating **service/infrastructure outcomes**, **deterministic code-based checks**, and **human judgment on ambiguous cases**.

---

## 1. Result Schema (Three Separate Layers)

Every evaluated case produces one record with three distinct groups so a server failure, a schema error, a wrong label, and an ambiguous case are never conflated.

### A. `service_outcome` (Infrastructure / Transport Layer)
- `status`: `"ok"` | `"timeout_exhausted"` | `"http_or_network_error"` | `"client_error_non_retryable"` | `"caller_cancelled"`
- `http_status`: integer HTTP status mapped by `api.py` (`200`, `502`, `504`)
- `source_mode`: `"live local"` | `"fixture"` | `"fallback"`
- `attempts`: integer (`1..max_attempts`)
- `elapsed_ms`: float

### B. `automatic_checks` (Deterministic Code-Based Graders)
*(All fields are `null` if `service_outcome.status != "ok"`, because no model payload was returned to grade.)*
- `syntax_ok`: `bool` — `json.loads(raw_text)` succeeds
- `schema_ok`: `bool | null` — `TicketOutput.model_validate(parsed)` succeeds (`null` if `syntax_ok` is `false`)
- `category_member_ok`: `bool | null` — `category` is in `{"auth", "bug", "network", "outage", "storage"}`
- `urgency_member_ok`: `bool | null` — `urgency` is in `{"low", "medium", "high"}`
- `ticket_id_grounded_ok`: `bool | null` — `ticket_id` is `None` OR explicitly appears in the input `ticket_text`
- `category_exact_match`: `bool | null` — `predicted.category == gold_label` (only for `case_type == "classification"`; `urgency` has no gold label in `data/tickets/tickets.jsonl`, so only membership is checked)

### C. `human_assessment` (Ambiguity & Reviewer Judgment)
- `is_ambiguous`: `bool` — whether reasonable reviewers can disagree on the category given only the ticket text
- `acceptable_categories`: `list[str]` — acceptable labels for ambiguous cases (e.g. `["auth", "bug"]`)
- `human_verdict`: `"pass"` | `"acceptable_alternative"` | `"fail"` | `"not_reviewed"` | `null` (`null` on infra failure)
- `reviewer_notes`: `str | null` — short justification citing the evidence

### Denominator Rule (Timeouts & Failures)
- **End-to-end accuracy:** `(count of category_exact_match == true) / (total eligible classification cases attempted)`
  - Timeouts and network outages **stay in the denominator** even though there is no returned label to score (`category_exact_match` is `null`, counted as `0` correct).
  - Example: out of `17` eligible `dev` cases, if `2` time out, `12` match the gold label, and `3` predict the wrong category, end-to-end accuracy is `12 / 17` (`70.6%`).
- **Completed-only accuracy (diagnostic only):** `(count of category_exact_match == true) / (count of schema_ok == true)`
  - In the same example, completed-only accuracy is `12 / 15` (`80.0%`). Always report both; never report completed-only without end-to-end.

---

## 2. Code-Based Checks (Rules, True Examples, Counterexamples)

### Check 1: JSON Syntax Validity (`syntax_ok`)
- **Rule:** `json.loads(raw_text)` parses without raising `json.JSONDecodeError`. No markdown fences or trailing prose.
- **True example:**
  `{"category": "auth", "urgency": "medium", "ticket_id": null}` → `syntax_ok: true`
- **Counterexample:**
  `` ```json\n{"category": "auth", "urgency": "medium", "ticket_id": null}\n``` `` or `{"category": "auth",}` → `syntax_ok: false` (`error_type: "syntax"`)

### Check 2: Schema Validity (`schema_ok`)
- **Rule:** `TicketOutput.model_validate(parsed)` succeeds with `ConfigDict(extra="forbid")`: all required keys (`category`, `urgency`) present, `ticket_id` is `str | None`, and no extra/unknown keys.
- **True example:**
  `{"category": "outage", "urgency": "high", "ticket_id": "T-19"}` → `schema_ok: true`
- **Counterexample:**
  `{"category": "outage", "urgency": "high", "extra": 123}` or `{"category": "outage"}` (missing `urgency`) → `schema_ok: false` (`error_type: "schema"`)

### Check 3: Category & Urgency Membership (`category_member_ok`, `urgency_member_ok`)
- **Rule:**
  - `category` must be one of `"auth" | "bug" | "network" | "outage" | "storage"`.
  - `urgency` must be one of `"low" | "medium" | "high"`.
- **True example:**
  `{"category": "storage", "urgency": "low", "ticket_id": null}` → `category_member_ok: true`, `urgency_member_ok: true`
- **Counterexample:**
  `{"category": "billing", "urgency": "critical", "ticket_id": null}` → `category_member_ok: false`, `urgency_member_ok: false` (rejected by `TicketOutput` schema)

### Check 4: Exact Expected Category (`category_exact_match`)
- **Rule:** For `case_type == "classification"`, `predicted.category == row["label"]`. (Note: `tickets.jsonl` has gold labels for `category` only, not `urgency`.)
- **True example:**
  Case `c-004` (`"Connection Refused"`, gold `"outage"`), model outputs `{"category": "outage", "urgency": "high", "ticket_id": null}` → `category_exact_match: true`
- **Counterexample:**
  Case `c-004` (`"Connection Refused"`, gold `"outage"`), model outputs `{"category": "network", "urgency": "high", "ticket_id": null}` → `schema_ok: true`, `category_member_ok: true`, `category_exact_match: false`

### Check 5: `ticket_id` Supported by Input (`ticket_id_grounded_ok`)
- **Rule:** `ticket_id` must be `None` OR a substring of the exact `ticket_text` sent to the model. When classifying from `title` alone, `known_ids` must be `None` so IDs from other rows in `tickets.jsonl` are not treated as grounded.
- **True example:**
  Input `"Bug T-19: checkout fails"`, output `"ticket_id": "T-19"` → `ticket_id_grounded_ok: true`
  Input `"Login fails"`, output `"ticket_id": null` → `ticket_id_grounded_ok: true`
- **Counterexample:**
  Input `"Login fails"` (no ID in text), output `"ticket_id": "T-001"` (even though `T-001` exists in `tickets.jsonl`) → `ticket_id_grounded_ok: false` (`error_type: "source_evidence"`)

---

## 3. Ambiguous `dev` Case Walkthrough

- **Case ID:** `c-011` (`split`: `dev`, `family_id`: `fam-reset-email`)
- **Input sent to classifier (`title`):** `"Reset email delayed"`
- **Gold label in `tickets.jsonl`:** `"auth"`
- **Why it is ambiguous:**
  - `auth` is justified because password-reset/recovery is part of authentication access.
  - `bug` is also a plausible interpretation under `prompts/v4_structured.txt` (`"undesired outcomes in the software"`), because the prompt's `auth` definition (`"issues related to login fails , access denied"`) does not explicitly mention delayed reset emails.
- **Acceptable interpretations:** `["auth", "bug"]`
- **Evidence a reviewer must see:**
  1. `case_id` (`c-011`) and raw `title` (`"Reset email delayed"`)
  2. Gold `label` (`"auth"`)
  3. Prompt version and category definitions (`prompts/v4_structured.txt`)
  4. `service_outcome` (`status`, `attempts`, `elapsed_ms`)
  5. Raw model output string and parsed fields

### Candidate Output A (`auth`)
Raw output: `{"category": "auth", "urgency": "medium", "ticket_id": null}`
```json
{
  "service_outcome": { "status": "ok", "http_status": 200, "source_mode": "live local", "attempts": 1, "elapsed_ms": 1420.0 },
  "automatic_checks": {
    "syntax_ok": true,
    "schema_ok": true,
    "category_member_ok": true,
    "urgency_member_ok": true,
    "ticket_id_grounded_ok": true,
    "category_exact_match": true
  },
  "human_assessment": {
    "is_ambiguous": true,
    "acceptable_categories": ["auth", "bug"],
    "human_verdict": "pass",
    "reviewer_notes": "Matches gold label 'auth' and is grounded with ticket_id=null."
  }
}
```

### Candidate Output B (`bug`)
Raw output: `{"category": "bug", "urgency": "medium", "ticket_id": null}`
```json
{
  "service_outcome": { "status": "ok", "http_status": 200, "source_mode": "live local", "attempts": 1, "elapsed_ms": 1380.0 },
  "automatic_checks": {
    "syntax_ok": true,
    "schema_ok": true,
    "category_member_ok": true,
    "urgency_member_ok": true,
    "ticket_id_grounded_ok": true,
    "category_exact_match": false
  },
  "human_assessment": {
    "is_ambiguous": true,
    "acceptable_categories": ["auth", "bug"],
    "human_verdict": "acceptable_alternative",
    "reviewer_notes": "Exact match fails against gold 'auth', but 'bug' is reasonable given v4_structured.txt does not list reset emails under auth. Not an infra failure."
  }
}
```

---

## 4. Distinct Scoring of the Four Required Failure Cases

1. **Well-formed but wrong label** (`c-004`: `"Connection Refused"`, gold `"outage"`, output `{"category": "network", "urgency": "high", "ticket_id": null}`):
   - `service_outcome.status`: `"ok"` (`200`)
   - `automatic_checks`: `syntax_ok=true`, `schema_ok=true`, `category_member_ok=true`, `urgency_member_ok=true`, `ticket_id_grounded_ok=true`, **`category_exact_match=false`**
   - `human_assessment`: `is_ambiguous=false`, `human_verdict="fail"` (clear misclassification; prompt defines connection refused as `outage`).

2. **Invented ID** (`c-011`: `"Reset email delayed"`, output `{"category": "auth", "urgency": "medium", "ticket_id": "T-800"}`):
   - `service_outcome.status`: `"ok"` (model responded, API returns `502` with `error_type="source_evidence"`)
   - `automatic_checks`: `syntax_ok=true`, `schema_ok=true`, `category_member_ok=true`, `urgency_member_ok=true`, **`ticket_id_grounded_ok=false`**, `category_exact_match=true` (or `null` if rejected at validation)
   - `human_assessment`: `human_verdict="fail"`, `reviewer_notes="Model hallucinated ticket_id 'T-800' not present in input."`

3. **Ambiguous case** (`c-011`: `"Reset email delayed"`, gold `"auth"`, output `{"category": "bug", "urgency": "medium", "ticket_id": null}`):
   - `service_outcome.status`: `"ok"` (`200`)
   - `automatic_checks`: all format/grounding checks `true`, `category_exact_match=false`
   - `human_assessment`: `is_ambiguous=true`, **`human_verdict="acceptable_alternative"`** (ambiguity recorded separately from model/infra crashes).

4. **Timeout** (`c-004`: `"Connection Refused"`, Ollama fails to respond within budget):
   - `service_outcome`: **`status="timeout_exhausted"`**, `http_status=504`, `attempts=3`
   - `automatic_checks`: **all `null`** (no output to parse or score)
   - `human_assessment`: `human_verdict=null`
   - **Aggregate impact:** Still counted in the **end-to-end denominator** (`0` added to numerator, `+1` to denominator).
