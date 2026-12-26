# My learning log

## Day 01

- The starter printed `Ready for Week 1`. Changing the greeting to `Changed for test` made the assertion fail. After restoring the greeting, the setup test and both ticket tests passed together (`3 passed`).
- Diagnostic score from the initial attempts was 67/100 (data 15/25, API 16/25, SQL 19/25, Python 17/25).
- I explained how a composite index helps fetch one tenant’s latest open tickets.
- My ticket tests raised `NameError` because the example lists were in another file. I want to practice writing assertions for malformed inputs.
- Next review date:
- API spend:

## Day 02

- Day and date: Day 02
- File or commit showing my work: `normalizer.py`, `test_normalizer.py`
- One example that worked and why: Normalized dirty ticket dicts by stripping whitespace and converting status to lowercase.
- One failure I tested or mistake I made: Handled missing required fields (`id`, `status`, `title`) by raising `ValueError`.
- Result or score: 4 passed in pytest.
- Next review date and actual API spend: $0.00

## Day 03

- Day and date: Day 03 (2026-11-10)
- File or commit showing my work: `import_tickets.py`
- One example that worked and why: Parsed `tickets.jsonl` line-by-line; JSONL format allows fault isolation so 18 valid records process cleanly even when lines 19 and 20 fail.
- One failure I tested or mistake I made: Line 19 had missing `id` (domain schema failure), Line 20 had truncated JSON (syntax `JSONDecodeError`). Handled missing CLI argument (`len(sys.argv) < 2`) and `FileNotFoundError`.
- Result or score: 18 accepted, 2 rejected. Baseline tests pass.
- Next review date and actual API spend: $0.00

## Day 04

- Day and date: Day 04 (2026-11-11)
- File or commit showing my work: `test_normalizer.py`, `test_import_tickets.py`
- One example that worked and why: Parametrized invalid ticket tests using `@pytest.mark.parametrize` and tested recovery after broken lines with `tmp_path`. Used `unittest.mock.patch` to simulate `OSError` disk failure.
- One failure I tested or mistake I made: Mutation test: temporarily removed `.lower()` from `normalizer.py` and confirmed `test_tickets` failed with `ValueError: status not a valid one`.
- Result or score: 9 passed in pytest.
- Next review date and actual API spend: $0.00

## Day 05

- Day and date: Day 05 (2026-11-11)
- File or commit showing my work: `api.py`, `client.ts`
- One example that worked and why: Built FastAPI endpoint `POST /tickets/normalize` and called it from TypeScript (`client.ts` via Node 22 native type-stripping). Valid payload returned 200 with cleaned ticket; missing ID returned 422 with validation reason.
- One failure I tested or mistake I made: Simulated server shutdown to compare application-level 422 validation (L7, observable, healthy server) with transport-level `ECONNREFUSED` (L4, zero server-side observability).
- Result or score: 200 OK and 422 Unprocessable Entity verified via Swagger and TypeScript client.
- Next review date and actual API spend: $0.00

## Day 06

- Day and date: Day 06 (2026-11-12)
- File or commit showing my work: `checkpoint/normalizer.py`, `checkpoint/import_tickets.py`, `checkpoint/api.py`, `checkpoint/test_checkpoint.py`, `checkpoint/requirements.txt`
- One example that worked and why: Rebuilt the full ticket ingestion and API pipeline from scratch in `checkpoint/`. Verified end-to-end with 6 tests using FastAPI `TestClient`, pytest fixtures, and `unittest.mock`.
- One failure I tested or mistake I made: Closed-book quiz: analyzed mutable default argument reuse and input validation (4xx) vs dependency failure (5xx). Tested duplicate ID rejection and empty string edge cases.
- Result or score: Quiz: 8.0/10. Practical: 100/100 (40 behavior, 25 tests/evidence, 20 explanation, 15 reproducibility). 15/15 tests passed.
- Next review date and actual API spend: $0.00

## Day 08

- Day and date: Day 08 (2026-11-17)
- File or commit showing my work: `data/tickets/tickets.jsonl`, `data/tickets/split_manifest.json`, `split_tickets.py`, `test_split_tickets.py`
- One example that worked and why: Built 100 reviewed synthetic tickets across 35 families (`auth`, `bug`, `network`, `outage`, `storage`, plus `validation_reject`) and generated a family-safe `60 / 20 / 20` split manifest (`51+9` train, `17+3` dev, `17+3` held_out) with `verify_manifest` confirming zero shared families and all 5 categories in `train`.
- One failure I tested or mistake I made: Swapped one `train` and one `dev` case ID in a deep-copied manifest to verify `verify_manifest` raises `ValueError` on a copied/leaked family across splits (because a reworded copy across `train` and `dev` lets the model memorize near-duplicates and inflates the score). Also caught `dict` vs `set` return formatting and `Path` vs `read_text` bugs during testing.
- Result or score: 20 passed in pytest (`test_split_tickets.py` + existing suite).
- Next review date and actual API spend: $0.00

## Day 09

- Day and date: Day 09 (2026-11-17)
- File or commit showing my work: `vector_math.py`, `test_vector_math.py`
- One example that worked and why: Implemented arbitrary-dimension `dot`, `length` (via `dot(x, x) ** 0.5`), and `cosine` for `A=(1,0)`, `B=(1,1)`, `C=(0,2)`. Doubling `B` to `(2,2)` doubled `dot` and `length` while `cosine` stayed `1 / sqrt(2)` because the scaling factor cancels out in the numerator and denominator.
- One failure I tested or mistake I made: Tested mismatched dimensions in `dot` and zero-length vector `(0,0)` in `cosine`, both raising `ValueError`. Also caught a test mistake where `cosine` was initially asserted to double on scaling.
- Result or score: 4 passed in pytest (`test_vector_math.py`).
- Next review date and actual API spend: $0.00

## Day 10

- Day and date: Day 10 (2026-11-18)
- File or commit showing my work: `metrics.py`
- One example that worked and why: Implemented `results(actual, predicted)` in `metrics.py` to count `TP=2, TN=6, FP=1, FN=1` for `actual=(1,1,1,0,0,0,0,0,0,0)` and `predicted=(1,0,1,1,0,0,0,0,0,0)`, giving `precision=0.6667`, `recall=0.6667`, `f1=0.6667`, and `accuracy=0.8`. Added length validation (`ValueError`) and an explicit zero-denominator convention returning `0.0`.
- One failure I tested or mistake I made: Tested all-zero predictions `(0,0,0,0,0,0,0,0,0,0)`, which gave `accuracy=0.7` (70%) while `precision=0.0`, `recall=0.0`, and `f1=0.0` (`FN=3`). A False Negative (`FN`) leaves an urgent user waiting, showing how overall accuracy hides a missed minority class.
- Result or score: Verified both prediction cases via `python metrics.py` with zero-denominator guards active.
- Next review date and actual API spend: $0.00

## Day 11

- Day and date: Day 11 (2026-11-18)
- File or commit showing my work: `train_baseline.py`, `baseline_dev_report.json`
- One example that worked and why: Built a `TfidfVectorizer` + `LogisticRegression` pipeline fit only on `train` (using `ticket["title"]` only, with no IDs, gold labels, or split names) and evaluated on `dev` while excluding `15` `validation_reject` cases. Saved per-ticket predictions and per-class precision/recall/F1/support to `baseline_dev_report.json`.
- One failure I tested or mistake I made: Traced miss `c-004` (`"Connection Refused"`, gold `outage`, predicted `network`): `"refused"` never appeared in `train` (out-of-vocabulary, ignored by TF-IDF), leaving only `"connection"` (`tfidf=1.000, weight=0.266` toward `network`). Shows why exact-word ML struggles on unseen phrasing across a family-safe split and why fitting on `dev` would leak vocabulary.
- Result or score: `dev` accuracy `0.24` across `17` cases (`macro avg` F1 `0.19`: `storage` `0.40`, `auth` `0.29`, `network` `0.25`, `bug` `0.00`, `outage` `0.00`).
- Next review date and actual API spend: $0.00

## Day 12

- Day and date: Day 12 (2026-11-19)
- File or commit showing my work: Conceptual trace in `LEARNING-LOG.md` (no code changes)
- One example that worked and why: Traced `"Login fails after reset"` through both paths: (1) **Decoder / generation** uses causal attention (`"after"` only sees `"Login fails"`, never `"reset"`) to score and pick the next token one at a time to draft a reply; (2) **Encoder / embedding** uses bidirectional attention (`"after"` sees both `"Login fails"` and `"reset"`) and pools token vectors into one fixed-size vector for cosine similarity when comparing issue descriptions. Also distinguished pretraining (next-token prediction) from instruction tuning (task/response examples) and how BPE tokenizers map subword tokens to integer token IDs.
- One failure I tested or mistake I made: Analyzed why a plausible next token can still give a bad support answer: an LLM predicts statistically probable text rather than verified facts—e.g., seeing `"something went wrong"` and replying `"try again later"` when the real cause is a specific runtime error that needed to be surfaced.
- Result or score: Redrew both paths from memory, named each output, and explained the hallucination/plausibility failure mode.
- Next review date and actual API spend: $0.00

## Day 13

- Day and date: Day 13 (2026-11-19 to 2026-11-22)
- File or commit showing my work: `benchmark.py`, `train_baseline.py`, `test_benchmark.py`, `benchmark_dev_report.json`, `baseline-report.md`
- One example that worked and why: Compared three methods (`majority`, `word_rule`, `ml` TF-IDF + LogisticRegression) on the exact same 17 valid `dev` IDs with 15 `validation_reject` cases excluded and zero family leakage across `train`/`dev`/`held_out`. `word_rule` won (`0.71` accuracy, `0.74` macro F1) vs `ml` (`0.24` / `0.19`) and `majority` (`0.18` / `0.06`), and hand-verified `outage` counts (`majority`: `TP=0, FP=0, FN=3`; `word_rule`: `TP=2, FP=0, FN=1` → `P=1.00, R=0.67, F1=0.80`; `ml`: `TP=0, FP=0, FN=3`).
- One failure I tested or mistake I made: Caught a swapped parameter order in `run_baseline(train_labels, train_texts, dev_texts)` that caused `ml` to train on labels and predict ticket titles (`0.00` accuracy), plus a chained `!=` bug and `"heldout"` vs `"held_out"` key mismatch in `test_benchmark.py`.
- Result or score: Quiz: `10/10` (Q1–Q5 all 2/2). Practical: `95/100` (`40/40` behavior, `25/25` tests/evidence, `15/20` explanation—hand-verified counts myself, report drafted with AI assistance, `15/15` reproducibility). `19 passed` in `pytest` (`support-assistant`, excluding `checkpoint`).
- Next review date and actual API spend: $0.00

## Day 14

- Day and date: Day 14 (2026-11-22)
- File or commit showing my work: `baseline-report.md`, `metrics.py`
- One example that worked and why: Recomputed `TP=3, FP=2, FN=1, TN=4` by hand (`P=0.6`, `R=0.75`, `F1=2/3 ≈ 0.6667`) and verified it with `metrics.py::results()`; explained that reducing `FN` improves recall because `FN` sits in the recall denominator `TP / (TP + FN)`.
- One failure I tested or mistake I made: Explained overfitting in my own words (a model memorizing recurring training-family words fails on unseen phrasing/synonyms in new families, as seen with TF-IDF `ml` vs `word_rule`), and rewrote Section 6 of `baseline-report.md` in my own words.
- Result or score: Week 2 gate **PASSED** — Quiz `10/10`, Practical `95/100`, `19 passed` in `pytest`.
- Next review date and actual API spend: 2026-12-06 | $0.00

## Day 15

- Day and date: Day 15 (2026-11-23)
- File or commit showing my work: `model_adapter.py`, `fixtures/day15.json`
- One example that worked and why: Installed Ollama on Windows (`13th Gen Intel(R) Core(TM) i5-13450HX`, `15.7 GB` RAM) and pulled `qwen3:1.7b` (model ID `8f68893c685c`). Built `model_adapter.py` with a typed `AdapterResponse` `@dataclass` and `generate_reply(...)` supporting `live local` (`POST http://localhost:11434/api/generate`, `stream=False`, `num_ctx=2048`, `concurrency=1`) and `fixture` replay from `fixtures/day15.json`. Both modes returned explicit `mode` labels and recorded settings.
- One failure I tested or mistake I made: Stopped both `ollama` and `ollama app` processes and verified `fixture` mode still succeeded (`ok=True, mode='fixture'`) while `live local` returned `ok=False, mode='live local', text=None, error='[WinError 10061] No connection could be made because the target machine actively refused it'`. Also caught `httpx.HTTPStatusError` missing `ConnectError` (fixed to `httpx.HTTPError`), `error=err(str)` typo, and missing `"stream": False` / `"num_ctx": 2048` in the initial draft.
- Result or score: Both Day 15 Done-when checks verified (`live local` + `fixture` replay + stopped-server failure).
- Next review date and actual API spend: $0.00

## Day 16

- Day and date: Day 16 (2026-11-24)
- File or commit showing my work: `compare_prompts.py`, `prompts/v1_vague.txt`, `prompts/v2_definitions.txt`, `prompts/v3_few_shot.txt`, `prompt_comparison_report.json`, `model_adapter.py` (`temperature=0`)
- One example that worked and why: Compared 3 prompts across the same 10 balanced `dev` tickets (`30` `live local` calls) with fixed settings (`qwen3:1.7b`, `num_ctx=2048`, `concurrency=1`, `temperature=0`). `v2` (explicit category definitions) scored **`9/10`** (`0` invalid) vs `v3` (train-only few-shot examples) **`7/10`** (`0` invalid) and `v1` (vague) **`0/10`** (`10/10` `invalid_output`). On `c-004` (`"Connection Refused"`) and `c-025` (`"All API requests get connection refused"`), `v2` improved over `v1` (`invalid_output` → `outage`) because `v2` explicitly defined `outage` as refusing connections, whereas `v3` regressed to `network` because a single `"Web portal completely down"` example wasn't enough to disambiguate connection-refused errors.
- One failure I tested or mistake I made: Observed failure on `c-011` (`"Reset email delayed"`, expected `auth`): both `v2` and `v3` predicted `bug` because neither prompt explicitly mentioned password-reset/recovery emails under `auth`. Also noted how few-shot examples in `v3` consume part of the shared `2,048`-token `num_ctx` input budget on every call (while restricting output to one word keeps output tokens minimal).
- Result or score: `v1`: `0/10` (`10` invalid), `v2`: `9/10` (`0` invalid), `v3`: `7/10` (`0` invalid) across all 30 `live local` attempts.
- Next review date and actual API spend: $0.00

## Day 17

- Day and date: Day 17 (2026-11-25)
- File or commit showing my work: `prompts/v4_structured.txt`, `output_validator.py`, `test_output_validator.py`
- One example that worked and why: Built `TicketOutput` (`pydantic.BaseModel` with `ConfigDict(extra="forbid")`), `ValidationResult`, and `validate_output(...)` enforcing syntax (`json.loads`), schema (`model_validate`), and source-evidence grounding (`ticket_id` must appear in `ticket_text` or `known_ids`, while `ticket_id=None` is accepted when absent). Live-tested `prompts/v4_structured.txt` on `qwen3:1.7b` (`Bug T-19: checkout fails` → `"T-19"`, `Login fails` → `null`).
- One failure I tested or mistake I made: Tested malformed JSON (`syntax`), unknown category `"billing"` & unexpected `"illegal_field"` (`schema`), and invented `ticket_id: "c-011"` on `"Login fails"` (`source_evidence`). Also caught a subtle Pydantic v2 bug (`ticket_config` instead of reserved `model_config`) and unreachable nested `try/except` in `output_validator.py`. Noted that a schema-valid + grounded output like `{"category": "bug", "urgency": "medium", "ticket_id": null}` for `"Reset email delayed"` (`auth`) still passes `validate_output` because the validator checks structure and ID grounding, not semantic category correctness.
- Result or score: `31 passed` in `pytest -q` (6 new validator tests + 25 existing tests).
- Next review date and actual API spend: $0.00

## Day 18

- Day and date: Day 18 (2026-11-30)
- File or commit showing my work: `model_adapter.py`, `test_model_adapter.py`
- One example that worked and why: Added per-attempt timeout (`per_attempt_timeout_s`), total deadline budget (`total_budget_s`), bounded retry backoff (`sleep(min(backoff_s, remaining))`), caller cancellation (`is_cancelled`), and injectable `transport`/`clock`/`sleep` to `model_adapter.py`. Verified the Day 18 deadline trace offline (`total_budget_s=1.0`, `per_attempt_timeout_s=0.6`, `backoff_s=0.15`): attempt 1 took `0.4s` and timed out, and attempt 2 received `0.45s` (`1.0 - 0.4 - 0.15`) and succeeded (`attempts=2`).
- One failure I tested or mistake I made: Tested caller cancellation during backoff (`calls=1`, `error_type="caller_cancelled"`), non-retryable invalid JSON (`attempts=1`, `error_type="invalid_response"`), non-retryable `400` client error (`attempts=1`, `error_type="client_error_non_retryable"`), and all-attempts timeout exhaustion (`attempts=3`, `error_type="timeout_exhausted"`). Also caught `from sys import last_traceback, last_type` auto-import, `'timeout_exhaused'` typo, and passing `fake_transport` positionally instead of keyword-only `transport=fake_transport`.
- Result or score: `36 passed` in `pytest -q` (5 new offline adapter failure tests + 31 existing tests).
- Next review date and actual API spend: $0.00

## Day 19

- Day and date: Day 19 (2026-12-01)
- File or commit showing my work: `cost_estimate.py`, `test_cost_estimate.py`, `measure_calls.py`, `day19_measurements.json`, `model_adapter.py`
- One example that worked and why: Extended `model_adapter.py` to capture `num_predict`, `input_tokens`, `output_tokens`, `done_reason`, `truncated`, and `tokens_missing`, and built `cost_estimate.py` to sum tokens across retries, flag missing token counts (`tokens_missing=True`), and keep `actual_local_api_spend_usd = 0.0`. Hand-verified hypothetical API cost on `v4_repeat` (`242` in, `128` out → `$0.000313`) + `v1_capped` (`28` in, `8` out → `$0.000026`) = `$0.000339` at `$0.50/1M` input & `$1.50/1M` output vs `$0.00` local spend.
- One failure I tested or mistake I made: Observed `v4` cold-start timing out (`62297.0 ms`, `ok=False`, missing tokens flagged by `estimate_cost`), and observed `truncated=True` (`done_reason="length"`) on both `v4_repeat` (`num_predict=128`, `text=""` because `qwen3:1.7b` spent all 128 tokens thinking) and `v1_capped` (`num_predict=8`). Explained why `temperature=0` alone does not guarantee identical outputs across hardware/runtimes/revisions: tiny floating-point rounding differences can flip near-tie logits and cascade into different subsequent tokens.
- Result or score: `42 passed` in `pytest -q` + live measurements saved in `day19_measurements.json`.
- Next review date and actual API spend: $0.00

## Day 20

- Day and date: Day 20 (2026-12-01 to 2026-12-03)
- File or commit showing my work: `api.py`, `test_api.py`, `fixtures/day20_classify.json`
- One example that worked and why: Wired `POST /tickets/classify` in `api.py` using `prompts/v4_structured.txt` (`num_predict=512`), `generate_reply` via FastAPI `Depends(get_adapter)`, and `validate_output`, returning typed `ClassifyResponse` JSON with explicit `source_mode`, `attempts`, and `elapsed_ms`. Verified a real `live local` request (`"Bug T-19: checkout fails"`) returning `200` (`category="bug"`, `urgency="medium"`, `ticket_id="T-19"`, `attempts=1`, `elapsed_ms=15031.0`) and offline `fixture` replay returning `200` (`source_mode="fixture"`, `category="auth"`).
- One failure I tested or mistake I made: Tested `422` on blank `title`, injected malformed model JSON (`502`, `error_type="syntax"`), injected timeout (`504`, `error_type="timeout_exhausted"`, `attempts=3`), and injected provider outage (`502`, `error_type="http_or_network_error"`, `attempts=3`)—all offline via `app.dependency_overrides[get_adapter]` with zero real network calls. Also caught `checkpoint/api.py` shadowing root `api.py` in full `pytest` (verified with `pytest --ignore=checkpoint -q`) and a missing `return` in `fake_transport`.
- Result or score: Week 3 Gate **PASSED** — Quiz `9/10`, Practical `100/100` (`40/40` behavior, `25/25` tests/evidence, `20/20` explanation, `15/15` reproducibility). `41 passed` in `pytest --ignore=checkpoint -q`.
- Next review date and actual API spend: $0.00

## Day 21

- Day and date: Day 21 (2026-12-03)
- File or commit showing my work: `prompts/v4_structured.txt`, `prompt_comparison_report.json`, `api.py`, `test_api.py`
- One example that worked and why: Compared prompt versions from Day 16 (`v1` `0/10` with `10` `invalid_output`, `v2` `9/10`, `v3` `7/10`) and carried forward `v4_structured` for Week 4. It keeps `v2`'s explicit category definitions (which resolved `c-004` and `c-025` `"Connection Refused"` → `outage`) while adding structured JSON output (`category`, `urgency`, `ticket_id`) for `validate_output` and `/tickets/classify`.
- One failure I tested or mistake I made: Contrasted non-retryable client `4xx` input validation (`test_classify_blank_title_returns_422` → `422`, `0` adapter calls) against bounded provider `5xx` outage/timeout retries (`test_classify_outage_bounded` → `502`, `error_type="http_or_network_error"`, `attempts=3`; `test_injected_timeout` → `504`, `error_type="timeout_exhausted"`, `attempts=3`). Decision retained: keep `v4_structured` with `num_predict=512` (reversing `num_predict=128` after Day 19 truncation). Remaining uncertainty: whether `v4_structured` misclassifies `c-011`-style `"Reset email delayed"` (`bug` vs `auth`) across the full dev set.
- Result or score: `5 passed` in `pytest -v test_api.py` (`36 passed` in `pytest -q --ignore=checkpoint --ignore=test_benchmark.py`). Week 3 complete.
- Next review date and actual API spend: 2026-12-12 | $0.00

## Day 22

- Day and date: Day 22 (2026-12-03 to 2026-12-07)
- File or commit showing my work: `eval/rubric.md`
- One example that worked and why: Designed a 3-layer evaluation rubric separating `service_outcome` (infra/timeouts), `automatic_checks` (`json.loads` syntax, Pydantic `TicketOutput` schema, category/urgency membership, exact category match, and `ticket_id` grounding), and `human_assessment` (ambiguity). Verified the denominator rule on `17` dev cases with `2` timeouts (`12/17` end-to-end vs. `12/15` completed-only) so timeouts stay in the end-to-end denominator.
- One failure I tested or mistake I made: Distinguished a schema failure (`"category": "incident"`, rejected by `TicketOutput` `Literal`) from a well-formed but wrong label (`c-004` `"Connection Refused"` predicted `"network"` instead of `"outage"`), an invented ID (`"T-001"` / `"T-800"` absent from input text, even if present in `tickets.jsonl`), and an ambiguous `dev` case (`c-011` `"Reset email delayed"`, `"auth"` vs. `"bug"`).
- Result or score: `eval/rubric.md` complete; all 4 failure modes and ambiguous walkthrough documented.
- Next review date and actual API spend: $0.00

## Day 23

- Day and date: Day 23 (2026-12-08)
- File or commit showing my work: `evaluate.py`, `test_evaluate.py`, `eval/runs/dev_live_local.jsonl`, `eval/runs/dev_baseline_*.jsonl`
- One example that worked and why: Built `evaluate.py` with `--split`, `--mode`, and offline `--aggregate` CLI flags, saving one inspectable JSONL row per case and recomputing per-class TP/FP/FN/support/precision/recall/F1 and failure totals from disk without calling Ollama. On the `17` `dev` classification cases, `LLM_V4` (`dev_live_local.jsonl`) scored `0.7647` (`13/17`, `auth` F1 `0.8889`, `storage` `1.0`, `bug` `0.8571`, `network` `0.75`) vs `word_rule` `0.7059` (`12/17`), `ml` `0.2353` (`4/17`), and `majority` `0.1765` (`3/17`), with baseline `unsupported_fields: ["urgency", "ticket_id"]` reported separately.
- One failure I tested or mistake I made: Observed `1` `syntax` error (`Expecting value: line 1 column 1`) and `0/3` recall on `outage` (`dev_live_local.jsonl`), keeping the `syntax` failure in the `17` end-to-end denominator (`13/17` rather than `13/16`). Also caught `open(...) as f` inside a list comprehension, `from evaluate.py import ...`, and missing zero-division guard on `f1` (verified via `test_aggregate_reconciles_synthetic_rows`).
- Result or score: `3 passed` in `test_evaluate.py` (`39 passed` in `pytest -q --ignore=checkpoint --ignore=test_benchmark.py`).
- Next review date and actual API spend: $0.00

## Day 24

- Day and date: Day 24 (2026-12-08)
- File or commit showing my work: `prompts/v4_structured.txt`, `eval/runs/dev_live_local_before_day24.jsonl`, `eval/runs/dev_live_local.jsonl`, `test_evaluate.py`
- One example that worked and why: Grouped the 4 `dev` failures from Day 23 (`c-004`, `c-025` symptom `wrong label` `network`; `c-026` symptom `parse error`/`syntax`; `c-011` `ambiguous gold label`) and targeted the largest group (`outage` vs `network`, 3/4 failures) with one prompt edit in `prompts/v4_structured.txt` excluding `"connection refused"` from `network` and clarifying dropped/refused connections under `outage`. Rerunning all `17` `dev` classification cases with identical settings improved accuracy from `13/17` (`0.7647`, `outage` F1 `0.00`, `1` `syntax` error) to `15/17` (`0.8824`, `outage` F1 `0.80`, `0` `syntax` errors, `0` regressions): `c-004` (`network` → `outage`) and `c-026` (`syntax` → `outage`) both fixed.
- One failure I tested or mistake I made: Two cases stayed wrong after the single prompt edit: `c-025` (`"All API requests get connection refused"`, `outage` → `network`) and `c-011` (`"Reset email delayed"`, `auth` → `bug`). Saved both before/after JSONL runs (`dev_live_local_before_day24.jsonl` and `dev_live_local.jsonl`) for inspection.
- Result or score: `15/17` (`0.8824`) on `dev` classification subset (`+2` improved, `2` stayed wrong, `0` regressions); `39 passed` in `pytest -q --ignore=checkpoint --ignore=test_benchmark.py`.
- Next review date and actual API spend: $0.00

## Day 25

- Day and date: Day 25 (2026-12-08)
- File or commit showing my work: `repeat_trials.py`, `eval/runs/day25_3trials_live_local.jsonl`
- One example that worked and why: Froze 10 balanced `dev` IDs (`c-011`, `c-013`, `c-071`, `c-073`, `c-054`, `c-056`, `c-025`, `c-026`, `c-007`, `c-039`) and ran 3 live `LLM_V4` trials (`30` attempts) vs. deterministic Week 2 baselines on the same 10 cases. `5/10` tickets were `3/3` consistent (`c-013`, `c-039`, `c-054`, `c-056`, `c-071`), and `LLM_V4` generalized on `c-026` (`"refusing connections"` → `outage` on `2/3` trials) where `word_rule` missed (`bug`).
- One failure I tested or mistake I made: `LLM_V4` scored `21/30` (`70.0%` end-to-end) vs. `word_rule` `8/10` (`80.0%`, `<1 ms`, `0` variation), even though completed-valid accuracy was `21/23` (`91.3%`): `4/10` tickets flipped across trials (`2` cold-start `timeout_exhausted` on Trial 1 at `62.3s` for `c-007`, `c-011`; `5` `syntax` errors including `c-025` `3/3` and `c-026`, `c-073` on Trial 1). On `c-011`, Trial 1 is scored as `service_outcome.status="timeout_exhausted"` while Trials 2–3 (`bug`) are `category_exact_match=false` / `human_assessment="acceptable_alternative"`. Decision: `word_rule` wins right now for deterministic `<1 ms` category routing, while `LLM_V4` is needed for messy phrasing/typos (`c-073`, `c-026`) and `urgency`/`ticket_id` once cold-start timeouts and JSON syntax reliability are tightened.
- Result or score: `30` labeled live attempts saved (`21/30 = 70.0%` end-to-end, `21/23 = 91.3%` completed-valid, `4.7–62.3s`) vs. `word_rule` `8/10` (`80.0%`), `majority` `2/10`, `ml` `2/10`.
- Next review date and actual API spend: $0.00

## Day 26

- Day and date: Day 26 (2026-12-09)
- File or commit showing my work: `eval/held_out_report.md`, `eval/runs/held_out_live_local.jsonl`, `eval/runs/held_out_word_rule.jsonl`, `README.md`, `eval/job_ads_mapping.md`, `evaluate.py`
- One example that worked and why: Froze commit `760d6fa` (`prompts/v4_structured.txt`, `qwen3:1.7b`, `num_predict=512`, `word_based_rule`, `eval/rubric.md`) before opening `held_out` once across all `20` cases (`17` classification + `3` `validation_reject`). On unseen families, `LLM_V4` beat `word_rule` (`11/17 = 64.71%` vs `7/17 = 41.18%`, and `11/12 = 91.7%` when JSON was valid), while `normalizer.py` rejected `3/3` (`100%`) `validation_reject` cases (`c-008`, `c-090`, `c-091`).
- One failure I tested or mistake I made: Observed `5/17` `syntax` errors (`c-027`, `c-028`, `c-036`, `c-074`, `c-075`, `7.5–11.0s`) and `1` wrong label (`c-009`: `outage` → `storage`) on `held_out`, while `word_rule` dropped from `70.6%` on `dev` to `41.2%` (`0/3` `network`, `10` `bug` false positives). Preserved `held_out` untouched without post-hoc prompt tuning, drafted Release A `README.md`, and mapped 5 real job postings with honest gaps in `eval/job_ads_mapping.md`.
- Result or score: `held_out` `LLM_V4` `11/17` (`0.6471`) vs `word_rule` `7/17` (`0.4118`), `validation_reject` `3/3`; `44 passed` in `pytest -q --ignore=checkpoint`.
- Next review date and actual API spend: $0.00

## Day 27

- Day and date: Day 27 (2026-12-09)
- File or commit showing my work: `output_validator.py`, `test_output_validator.py`, `requirements.txt`, `README.md`, tag `release-a`
- One example that worked and why: Passed Quiz 4 (`8/10`) and Gate A verification: ran live-local `POST /tickets/classify` (`"Login fails after password reset"` → `200`, `auth`, `3967.87 ms`), verified all injected failures (`422`, `502` syntax, `504` timeout, `502` outage) in `test_api.py`, and traced `held_out` failure `c-027` (`raw_output=""`, `syntax`, `7545.64 ms`) and `c-009` (`storage` vs `outage`) while preserving Day 26's frozen `held_out` scores at `27ffef2`. Added pinned `requirements.txt` and Gate A verdicts to `README.md`.
- One failure I tested or mistake I made: Reproduced and fixed a new defect in `output_validator.py`: `ticket_id: ""` previously returned `ok=True` because `"" in ticket_text` is `True` in Python. Added `test_empty_ticket_id_rejected` (`test_output_validator.py`), caught a missing `not` on the first fix attempt (`2 failed`), then fixed `if not validated.ticket_id.strip():` (`7 passed` in `test_output_validator.py`, `45 passed` full suite). Also observed live-local `"Bug T-19: checkout fails"` hallucinating `"c-19"`, caught by `source_evidence` (`502`).
- Result or score: Gate A **PASSED** — Quiz 4 `8/10`, Practical `95/100` (`40/40` behavior, `25/25` tests/evidence, `15/20` explanation, `15/15` reproducibility). `45 passed` in `pytest -q --ignore=checkpoint`. Tagged `release-a`.
- Next review date and actual API spend: $0.00

## Day 28

- Day and date: Day 28 (2026-12-09)
- File or commit showing my work: `README.md`, `eval/held_out_report.md`, `tag release-a` (`c30a035`)
- One example that worked and why: Verified `release-a` tag, `README.md`, `eval/held_out_report.md`, and `pytest -q --ignore=checkpoint` (`45 passed`) all agree. Logged 3 evidenced strengths: (1) `LLM_V4` generalizes semantically on unseen families (`11/17 = 64.71%` end-to-end and `11/12 = 91.7%` when JSON-valid on `held_out` vs. `word_rule` `7/17 = 41.18%`; `15/17 = 88.24%` on `dev`); (2) robust engineering pipeline (`45 passed` tests, bounded timeouts/retries returning `502`/`504`/`422`, `validate_output` catching syntax/schema/hallucinated IDs); (3) 3-layer `eval/rubric.md` separating infra failures from human-reviewed ambiguity.
- One failure I tested or mistake I made: Logged 3 concrete gaps: (1) CPU latency (`4.7–62.3s` per ticket, `2` cold-start `timeout_exhausted` `504`s on `c-007` and `c-011`) — identified as the **first gap a real user would notice** (mitigable in production via GPU-hosted inference or fast Flash-class models); (2) entry-level `qwen3:1.7b` JSON syntax failures (`5/17` on `held_out` e.g. `c-027` returning `""`, `5/30` on Day 25 `c-025` `3/3`); (3) ambiguous cases like `c-011` (`"Reset email delayed"` → `bug` vs `auth`).
- Result or score: Gate A **PASSED** (`Quiz 4: 8/10`, `Practical: 95/100`, `45 passed`). Week 4 complete; proceeding to **Day 29 (Week 5: Retrieval)** on `2026-12-10`.
- Next review date and actual API spend: 2026-12-10 | $0.00

## Day 29

- Day and date: Day 29 (2026-12-10)
- File or commit showing my work: `build_corpus.py`, `test_build_corpus.py`, `corpus/raw/` (40 docs), `corpus/manifest.jsonl`
- One example that worked and why: Built a reproducible 40-document corpus (34 Wikipedia pages via MediaWiki API + 6 local Markdown notes) split evenly across two synthetic tenants (`20` `acme_science`, `20` `beta_eng`). Each row in `corpus/manifest.jsonl` records `source_id`, `origin`, `license`, `version` (Wikipedia `revid` / `v1`), `local_path`, `sha256`, `owner`, and `tenant`, and `python build_corpus.py --verify` checks every file against its manifest hash.
- One failure I tested or mistake I made: Hit a real `429 Too Many Requests` rate limit from Wikipedia on back-to-back fetches; fixed it by pacing requests (`time.sleep(1.0)`) and adding a bounded retry loop using `Retry-After` with a `5 * (attempt + 1)` fallback. Also tested `hash_mismatch` (tampering a temporary copy in `tmp_path`) and `missing` file detection in `test_build_corpus.py` without altering originals.
- Result or score: `3 passed` in `test_build_corpus.py` (`48 passed` in `pytest -q --ignore=checkpoint`); `40/40` manifest files verified.
- Next review date and actual API spend: $0.00

## Day 30

- Day and date: Day 30 (2026-12-10 to 2026-12-11)
- File or commit showing my work: `ingest.py`, `test_ingest.py`, `corpus/extracted.jsonl`, `corpus/ingest_report.json`, `corpus/day30_excerpts.md`
- One example that worked and why: Built `ingest.py` with a heading-stack extractor (`parse_heading`, `extract_sections`) handling both Wikipedia (`==`/`===`) and Markdown (`#`/`##`) headings while stripping boilerplate sections (`See also`, `References`, `External links`, `Further reading`, `Notes`, `Bibliography`) via `skip_level`. Reconciled all `40/40` manifest docs (`40` extracted, `0` deduplicated, `0` failed) and saved before/after excerpts in `corpus/day30_excerpts.md` for `wiki-cache_invalidation` and `wiki-matter_wave` (where repeated `Electrons`/`Neutrons`/`Molecules` headings stay distinct via full `heading_path`).
- One failure I tested or mistake I made: Tested corrupted UTF-8 bytes (`UnicodeDecodeError`) and a missing file (`FileNotFoundError`) in a `tmp_path` copy (`test_ingest.py`) confirming fault isolation (`total=3`, `extracted=1`, `failed=2`) and cross-tenant deduplication preserving both tenants' `tenant`, `owner`, and `sections`. Hand-traced `extract_sections` across a nested boilerplate subheading (`=== Primary sources ===` under `== References ==`) to verify `level <= skip_level` exits skipping only at a sibling/parent heading.
- Result or score: `3 passed` in `test_ingest.py` (`51 passed` in `pytest -q --ignore=checkpoint`); `40/40` docs reconciled.
- Next review date and actual API spend: $0.00

## Day 31

- Day and date: Day 31 (2026-12-12 to 2026-12-13)
- File or commit showing my work: `chunker.py`, `test_chunker.py`, `corpus/chunks_heading.jsonl`, `corpus/day31_comparison.md`
- One example that worked and why: Implemented all 3 chunking strategies (`heading` 256/0 → `1,041` chunks, `token_80` 80/16 → `3,408` chunks, `token_160` 160/32 → `1,642` chunks) using `tokenizers` (`sentence-transformers/all-MiniLM-L6-v2` with `no_padding()` and `no_truncation()`), deterministic SHA-256 `chunk_id`s, exact `char_span` source reconstruction, and exported `1,041` heading-strategy chunks to `corpus/chunks_heading.jsonl`. Verified a concrete Spring Boot broken-boundary case (`NoSuchBeanDefinitionException` vs `@Repository`): `token_80` splits exception and fix across chunks while `heading` and `token_160` keep both intact.
- One failure I tested or mistake I made: (1) Caught default MiniLM 128-token padding/truncation during smoke testing and disabled both via `no_padding()`/`no_truncation()`. (2) Caught ~1% of chunks landing 1–2 tokens over `max_tokens` (`heading`: 5, `token_80`: 44, `token_160`: 14) from WordPiece re-tokenization at slice boundaries; added a trim-by-1 loop plus `start = max(end - overlap, start + 1)` to hit `0` over-limit across all `6,091` chunks with zero skipped tokens. (3) **Interview practice (deduplicate incident IDs preserving order):** self-corrected from using both a `set` and a `dict` down to a single `seen = set()` + `result = []` ($O(n)$ time / $O(u)$ space vs. $O(n^2)$ for list membership scans). **Correction:** replaced a size bound (`i < n`, `len(seen) <= n`) with the true correctness loop invariant—*after `i` items, `result` contains all unique IDs from `ids[:i]` in first-seen order with no duplicates and `seen == set(result)`*.
- Result or score: `5 passed` in `test_chunker.py` (`56 passed` in `pytest -q --ignore=checkpoint`); `0` over-limit chunks across all 3 strategies; `1,041` chunks written to `corpus/chunks_heading.jsonl`.
- Next review date and actual API spend: 2026-12-13 | $0.00

## Day 32

- Day and date: Day 32 (2026-12-13 to 2026-12-14)
- File or commit showing my work: `search_lexical.py`, `test_search_lexical.py`, `eval/retrieval_dev_questions.jsonl`, `eval/bm25_rankings.jsonl`
- One example that worked and why: Built a pure-Python BM25 lexical retriever (`search_lexical.py`, `k1=1.5`, `b=0.75`) over the `1,041` heading chunks with a hyphen/underscore-preserving tokenizer (`ERR-4017`, `FIN-RATIO-4017`, `ERR-8821` stay intact) and pre-ranking tenant/version filtering. Evaluated on 30 pre-labeled dev questions (`10` exact ID, `14` paraphrase, `6` unanswerable across `acme_science` & `beta_eng`): achieved `Top-1: 22/24` (`91.7%`, `10/10` exact IDs, `12/14` paraphrases), `Top-5: 24/24` (`100%`), and `0` cross-tenant leaks.
- One failure I tested or mistake I made: (1) Inspected both Top-1 paraphrase misses (`q-19` consistent hashing ranked #2 behind `wiki-database_index` due to SQL-sense `"joins"` + no stemming `remapping`/`remapped`; `q-23` rate limiting ranked #2 behind `wiki-content_delivery_network` due to synonyms `throttle`/`clients` + short-chunk length boost) and observed unanswerable queries (`q-25`–`q-30`) still producing non-zero scores (`6.9–12.8`) from stopword overlaps. (2) **SQL interview practice (count open incidents per service, including zero):** initially attempted `INNER JOIN` + `WHERE status == open`. **Correction:** use `LEFT JOIN` with `AND i.status = 'open'` in the `ON` clause (putting it in `WHERE` turns `LEFT JOIN` back into `INNER JOIN` by filtering out `NULL` rows!), `COUNT(i.incident_id)` instead of `COUNT(*)` (which counts the `NULL` row as `1`), single `=` / `'open'`, and `GROUP BY s.service_id, s.service_name`.
- Result or score: `4 passed` in `test_search_lexical.py` (`60 passed` in `pytest -q --ignore=checkpoint`); BM25 dev baseline `Top-1: 22/24`, `Top-5: 24/24`, `0` tenant leaks.
- Next review date and actual API spend: 2026-12-14 | $0.00

## Day 33

- Day and date: Day 33 (2026-12-14)
- File or commit showing my work: `rag_answer.py`, `test_rag_answer.py`, `eval/day33_trace.json`
- One example that worked and why: Wired the full end-to-end RAG loop (`search` → `select_passages` under token budget → `build_rag_prompt` → local Ollama `qwen3:1.7b` via `model_adapter.generate_reply` → `validate_rag_response` enforcing `source_evidence` citations against retained `source_id`s). Live local run on `"What causes ERR-4017?"` (`acme_science`, `k=3`, `context_budget=450`) returned `ok=True`, `abstained=False`, `citations=['local-note_sysdesign_cache_invalidation']`, `11.66s`, answer `"Uncoordinated expiration of a hot key leading to concurrent requests missing the cache simultaneously"` — verified by hand directly against retained chunk `3ff72e7ad98c1517`. On unanswerable `"What is the exact date of the next Bitcoin block reward halving?"`, `select_passages` dropped chunk #3 under budget and `qwen3:1.7b` cleanly abstained (`ok=True`, `abstained=True`, `citations=[]`, `"Insufficient evidence."`, `4.78s`).
- One failure I tested or mistake I made: (1) Initial `k=5, context_budget=900` hit `model_adapter.py`'s `30s` per-attempt CPU timeout (`Time budget exhausted` at `62.3s`), proving bounded timeouts protect callers; tightening to `k=3, context_budget=450` dropped latency to `4.8–11.7s`. (2) On the compound query `"What causes ERR-4017 and how do we mitigate it?"`, `## Standard Mitigations` lived under a separate heading without repeating `"ERR-4017"` and missed Top-3, causing the 1.7B model to ground the cause from chunk `3ff72e7ad98c1517` while inventing generic mitigations — caught by hand inspection and validator testing (`ungrounded_citation` verified in `test_rag_answer.py`). (3) **SQL vs. RAG:** Explained that structured counts (e.g., open incidents per service) belong in authorized SQL because SQL is deterministic over live rows with zero hallucination, whereas top-k RAG only sees a small slice of chunks and cannot aggregate across the full table.
- Result or score: `4 passed` in `test_rag_answer.py` (`64 passed` in `pytest -q --ignore=checkpoint`); both live-local answerable and unanswerable traces saved in `eval/day33_trace.json`.
- Next review date and actual API spend: 2026-12-15 (Day 34 ingestion checkpoint + version-leak drill) | $0.00

## Day 34

- Day and date: Day 34 (2026-12-15)
- File or commit showing my work: `test_checkpoint_week5.py`, `chunker.py`, `ingest.py`, `search_lexical.py`
- One example that worked and why: Built and passed the full Week 5 Ingestion Checkpoint (`test_checkpoint_week5.py`, `3 passed`): (1) re-ingesting twice without changes produces identical counts, chunk lengths, deterministic `chunk_id`s, and identical BM25 rankings; (2) editing `MARKER-OLD-4017` → `MARKER-NEW-9090` and bumping `v1` → `v2` removes `MARKER-OLD-4017` from search (`[]`) and retrieves the new `v2` chunk with a new `chunk_id`; (3) deleting `doc-a` (`acme_science`) while `doc-b` (`beta_eng`) shares identical text (`deduplicated == 1`) removes all `doc-a` chunks from `acme_science` search (`[]`) and storage while preserving `doc-b` for `beta_eng`.
- One failure I tested or mistake I made: Caught a test-driver bug where `test_update_and_version_bump_reaches_search` initially updated `row["version"] = "v2"` in memory without rewriting `manifest.jsonl` or re-running `run_pipeline()`, leaving `MARKER-OLD-4017` still in `chunks`; also caught a loop-overwrite bug on `manifest.jsonl` (`write_text` inside a loop) and an accidental shared `doc-a.md` path in the deletion test. Closed-book Week 5 Quiz: `9/10` (lost 1 point on Q5 for omitting a concrete overfitting example on held-out tuning leakage).
- Result or score: Week 5 Checkpoint **PASSED** — Quiz `9/10` (≥8), Practical `98/100` (`40/40` behavior, `25/25` tests/evidence, `18/20` explanation, `15/15` reproducibility); `67 passed` in `pytest -q --ignore=checkpoint`.
- Next review date and actual API spend: 2026-12-16 (Day 35 weak-retrieval review) | $0.00

## Day 35

- Day and date: Day 35 (2026-12-15)
- File or commit showing my work: `eval/day35_search_review.md`, `eval/bm25_rankings.jsonl`
- One example that worked and why: Diagnosed the 10 weakest Day 32 BM25 rankings (`q-23`, `q-19`, `q-01`, `q-22`, `q-06`, `q-09`, `q-20`, `q-25`, `q-27`, `q-29`) across `manifest` → `extracted` → `chunks_heading` → `bm25_rankings`, confirming zero ingestion failures and saving the 10 IDs for Week 6–7 comparisons. Verified how to tell a missing page (`source_id` absent from `chunks_heading.jsonl` / failed in `ingest_report.json`) from a passage ranked too low (present in `chunks_heading.jsonl`, appears when expanding `k`). Ran a single-variable experiment on `q-23` changing only `"throttle"` → `"rate limiting"`: `wiki-rate_limiting` jumped from `#2` (`7.30`) behind `wiki-content_delivery_network` (`7.66`, `dl=24`) to sweeping `#1` (`19.46`), `#2` (`14.45`), `#3` (`11.51`), isolating vocabulary mismatch as the primary cause.
- One failure I tested or mistake I made: Needed hints initially to isolate one variable on `q-23` and connect `chunks_heading.jsonl` + `ingest_report.json` to distinguish missing index entries from low-ranked chunks. Also caught two structural issues for Week 6–7: `q-22` `#1` starts mid-sentence (`", International or Global..."`) from the 256-token cap, and `q-25`/`q-27`/`q-29` show unanswerable queries scoring `8.55–12.84` on stopwords/generic terms without an abstention score floor.
- Result or score: Week 5 complete — `10` weak retrieval cases diagnosed & saved (`eval/day35_search_review.md`); `67 passed` in `pytest -q --ignore=checkpoint`. Ready for **Week 6 (Vector Embeddings & Postgres/pgvector)**.
- Next review date and actual API spend: 2026-12-16 (Day 36: Cache Embeddings) | $0.00

## Day 43

- Day and date: Day 43 (2026-12-25)
- File or commit showing my work: `search_hybrid.py`, `test_search_hybrid.py`, `eval/hybrid_day_43.json`
- One example that worked and why: Implemented `reciprocal_rank_fusion` and `search_hybrid` (applying `tenant` and `version` filters to lexical and dense search before fusion, `rrf_k=60`, `candidate_k=20`, deterministic tie-break by `(-rrf_score, source_id, chunk_id)`). Verified on `q-01` (`exact_id`, `ERR-4017`) where fusion ranked both `local-note_sysdesign_cache_invalidation` chunks `#1` (`0.0328`, lex `#1`/dense `#1`) and `#2` (`0.0320`, lex `#3`/dense `#2`) ahead of `wiki-quantum_decoherence` (`#3`), and on `q-17` (`paraphrase`) where top-3 fused hits were all `local-note_sysdesign_cache_invalidation`, including chunk `3efc51d08b06a888` rescued from lexical `#8` + dense `#2` (`candidate_k=20`). Raw BM25 (`7.41–33.10`, unbounded/query-dependent) vs. cosine (`0.16–0.54`, bounded `[-1, 1]`) cannot be summed raw without BM25 drowning cosine; rank-only RRF avoids scale mismatch at the cost of losing score margin/gap (`q-17`'s `33.10` vs. `10.87` blowout compresses to `1/61` vs. `1/62`) and absolute match confidence.
- One failure I tested or mistake I made: (1) In `test_search_hybrid.py`, initially asserted `res["chunk_id"] == None` instead of `res["dense_rank"] is None`, swapped `scores[0]`/`scores[1]` in `test_duplicate_doesnt_double_vote`, and had a Timsort stability blind spot in `test_deterministic_tie_break` (fixed by also asserting swapped `(vector, keyword)` input order) plus moved the duplicate in `test_duplicate_doesnt_double_vote` to `[a, a, b]` so the non-shifted rank invariant for `b` is enforced (interview practice: merge two ranked lists with duplicates). (2) In `search_hybrid.py` `__main__`, initially appended raw `r` instead of `data` and projected raw `score` on `fused` instead of `rrf_score`/`lexical_rank`/`dense_rank` before fixing and regenerating `eval/hybrid_day_43.json`.
- Result or score: `4 passed` in `test_search_hybrid.py` (`10.12s`); `q-01` and `q-17` lexical, dense, and fused top-5 rankings saved in `eval/hybrid_day_43.json`.
- Next review date and actual API spend: 2026-12-26 (Day 44: Rerank a short candidate list) | $0.00

## Days 07–112

Copy this entry once per study day.

- Day and date:
- File or commit showing my work:
- One example that worked and why:
- One failure I tested or mistake I made:
- Result or score:
- Next review date and actual API spend:
