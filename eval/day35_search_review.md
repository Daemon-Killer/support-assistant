# Day 35 · Weak Retrieval Diagnosis (10 Cases)

Evaluated from Day 32 BM25 baseline (`eval/bm25_rankings.jsonl` over `corpus/chunks_heading.jsonl`, `Top-1: 22/24`, `Top-5: 24/24`).

## Saved Case IDs for Future Retrievers (Weeks 6–7)
`["q-23", "q-19", "q-01", "q-22", "q-06", "q-09", "q-20", "q-25", "q-27", "q-29"]`

## Diagnostic Rule: Missing from Index vs. Ranked Too Low
1. Check `corpus/ingest_report.json` and `corpus/chunks_heading.jsonl` for `(source_id, tenant)`: if absent, the page **never entered the index** (ingestion failure, wrong tenant, or empty extraction).
2. If present in `chunks_heading.jsonl` and returned when expanding `k` (`search(..., k=len(chunks))`) or sitting outside Top-1 / Top-5, the passage **is indexed but ranked too low** (or missed due to vocabulary/split boundaries).

## 10 Weakest / Diagnostic Queries

| ID | Type (`tenant`) | Pipeline Check (`manifest` → `extracted` → `chunks`) | Observed Top-3 (`bm25_rankings.jsonl`) | Earliest Verified Cause |
|---|---|---|---|---|
| `q-23` | `paraphrase` (`beta_eng`) | `wiki-rate_limiting` present (`4` chunks) | `#1 wiki-content_delivery_network` (`7.66`), `#2 wiki-rate_limiting` (`7.30`), `#3 wiki-content_delivery_network` (`7.04`) | **Query used different terms + short-chunk boost:** `"throttle"`, `"abusive"`, `"endpoints"` absent; short CDN chunk (`dl=24`) boosted on `"clients"`, `"from"`, `"can"`. |
| `q-19` | `paraphrase` (`beta_eng`) | `wiki-consistent_hashing` present (`14` chunks) | `#1 wiki-database_index` (`15.43`), `#2 wiki-consistent_hashing` (`12.43`), `#3 wiki-consistent_hashing` (`11.80`) | **Query used different terms + homonym:** `"remapping"`/`"remapped"` & `"rings"` absent; SQL `"joins"` (`df=1`) boosted wrong doc. |
| `q-01` | `exact_id` (`acme_science`) | `local-note_sysdesign_cache_invalidation` present (`4` chunks) | `#1 note_sysdesign_cache_invalidation` (`10.19`), `#2 wiki-quantum_decoherence` (`10.00`), `#3 note_sysdesign_cache_invalidation` (`9.88`) | **Split broke evidence + ranker noise:** heading split separated `## Standard Mitigations` from `ERR-4017` (`0.19` margin over decoherence on `"mitigate"`). |
| `q-22` | `paraphrase` (`beta_eng`) | `wiki-content_delivery_network` present (`23` chunks) | `#1 wiki-content_delivery_network` (`14.37`), `#2 wiki-replication_computing` (`11.26`), `#3 local-note_finance_pe_pb_roe` (`10.00`) | **Split broke boundary + ranker noise:** 256-token cap cut `#1` chunk mid-sentence (`", International or Global..."`); only `2/5` hits from CDN. |
| `q-06` | `exact_id` (`beta_eng`) | `local-note_quantum_epr_paradox` present (`4` chunks) | `#1 note_quantum_epr_paradox` (`19.34`), `#2 wiki-write_ahead_logging` (`10.25`), `#3 note_quantum_epr_paradox` (`7.75`) | **Ranker put unrelated short chunk above 2nd expected chunk:** generic term overlap inflated WAL (`10.25`) over EPR body sections lacking `"PHY-1935-EPR"`. |
| `q-09` | `exact_id` (`acme_science`) | `wiki-planck_constant` (`21`) & `wiki-photoelectric_effect` (`33`) present | `#1 wiki-planck_constant` (`17.64`), `#2 wiki-schr_dinger_equation` (`16.20`), `#3 wiki-planck_constant` (`14.85`) | **Ranker put expected #2 doc too low:** `"Planck"` + `"light"` ranked Schrödinger (`1.44` margin) ahead of `wiki-photoelectric_effect`. |
| `q-20` | `paraphrase` (`beta_eng`) | `wiki-write_ahead_logging` (`3`) & `wiki-database_transaction` (`5`) present | `#1 wiki-write_ahead_logging` (`12.89`), `#2 wiki-write_ahead_logging` (`11.14`), `#3 wiki-database_index` (`10.56`) | **Query used different terms + ranker overlap:** `"power crash"` missing from transaction doc; `"database"` lifted `wiki-database_index` to `#3`. |
| `q-25` | `unanswerable` (`beta_eng`) | Cross-tenant `ERR-4017` (`acme_science` only; absent in `beta_eng`) | `#1 wiki-sortino_ratio` (`11.80`), `#2 wiki-paxos_computer_science` (`11.71`), `#3 wiki-sharpe_ratio` (`8.53`) | **Absent from tenant + stopword scoring (uncertain threshold):** tenant isolation blocked `ERR-4017`, but generic words still scored `11.80`. |
| `q-27` | `unanswerable` (`acme_science`) | Cross-tenant `FIN-VAL-8821` (`beta_eng` only; absent in `acme_science`) | `#1 note_finance_sharpe_vs_sortino` (`12.84`), `#2 wiki-uncertainty_principle` (`7.32`), `#3 note_sysdesign_cache_invalidation` (`6.89`) | **Absent from tenant + partial term overlap:** `"screening"` / `"policy"` matched `FIN-RATIO-4017` note with `12.84` score. |
| `q-29` | `unanswerable` (`acme_science`) | Absent topic (Bitcoin not in corpus) | `#1 wiki-general_relativity` (`8.55`), `#2 wiki-uncertainty_principle` (`7.98`), `#3 wiki-planck_constant` (`7.73`) | **Absent from corpus + stopword scoring:** common question words scored `8.55` without a minimum-relevance abstention gate. |

## Smallest Distinguishing Experiment (`q-23`)
- **Question:** On `q-23`, did `wiki-rate_limiting` lose `#1` because of **short-chunk length normalization** (`wiki-content_delivery_network` `dl=24` vs `wiki-rate_limiting` `dl=73`) or **query vocabulary mismatch** (`"throttle"` vs `"rate limiting"`)?
- **Experiment:** Keep the index, `k1=1.5`, and `b=0.75` frozen; change only one phrase in `q-23` (`"throttle"` → `"rate limiting"`).
- **Observed Result:**
  - Original: `wiki-content_delivery_network` (`7.66`) > `wiki-rate_limiting` (`7.30`)
  - Single-change (`throttle` → `rate limiting`): `wiki-rate_limiting` jumps to **#1 (`19.46`), #2 (`14.45`), #3 (`11.51`)**
- **Conclusion:** Lexical vocabulary mismatch is the dominant cause—direct motivation for Week 6 dense vector retrieval.
