# Week 2 Baseline Report (`support-assistant`)

**Date:** 2026-11-20  
**Dev evaluation set:** 17 valid tickets (`excluded = 15` `validation_reject` cases)  
**Source artifacts:** `benchmark.py`, `train_baseline.py`, `benchmark_dev_report.json`, `test_benchmark.py`

---

## 1. Split & Data Integrity Checks

- **Family-safe splits:** Verified in `test_benchmark.py::test_no_family_leakage_across_splits` that `family_id` sets across `train`, `dev`, and `held_out` in `data/tickets/split_manifest.json` are pairwise disjoint (0 family leakage).
- **Identical dev IDs:** All three methods (`majority`, `word_rule`, `ml`) were evaluated on the exact same 17 ordered `dev` IDs (`dev_ids_ordered`).
- **Consistent invalid-input handling:** All three methods exclude the same `15` `validation_reject` records via `import_data()` (`test_invalid_inputs_excluded`).
- **Train label distribution (`n = 51`):** `storage` (11), `network` (11), `bug` (11), `auth` (10), `outage` (8). Deterministic tie-breaking selects `"bug"` alphabetically for the majority baseline.

---

## 2. Three-Method Comparison (`dev`, `n = 17`)

| Method | Accuracy | Macro F1 | Weighted F1 | Notes |
|---|---:|---:|---:|---|
| **1. Majority (`bug`)** | `0.18` | `0.06` | `0.05` | Always predicts `"bug"` (`1.00` recall on `bug`, `0.00` on all other 4 classes). |
| **2. Word-based rule** | **`0.71`** | **`0.74`** | **`0.69`** | Best overall; `network` and `storage` hit `1.00` F1, `auth` recall is low (`0.20`). |
| **3. Day 11 ML (TF-IDF + LogReg)** | `0.24` | `0.19` | `0.20` | Slightly beats majority, but gets `0.00` F1 on `bug` and `outage`. |

### Per-Class Breakdown

| Class (support) | Majority (P / R / F1) | Word Rule (P / R / F1) | ML TF-IDF (P / R / F1) |
|---|---:|---:|---:|
| `auth` (5) | 0.00 / 0.00 / 0.00 | 1.00 / 0.20 / 0.33 | 0.50 / 0.20 / 0.29 |
| `bug` (3) | 0.18 / 1.00 / 0.30 | 0.38 / 1.00 / 0.55 | 0.00 / 0.00 / 0.00 |
| `network` (3) | 0.00 / 0.00 / 0.00 | 1.00 / 1.00 / 1.00 | 0.20 / 0.33 / 0.25 |
| `outage` (3) | 0.00 / 0.00 / 0.00 | 1.00 / 0.67 / 0.80 | 0.00 / 0.00 / 0.00 |
| `storage` (3) | 0.00 / 0.00 / 0.00 | 1.00 / 1.00 / 1.00 | 0.29 / 0.67 / 0.40 |

---

## 3. Hand-Verified Class Counts (`outage` under `word_rule`)

Checking all 17 `dev` predictions in `benchmark_dev_report.json` for `outage`:
- `c-004` (`"Connection Refused"`): gold = `outage`, predicted = `outage` → **TP**
- `c-025` (`"All API requests get connection refused"`): gold = `outage`, predicted = `outage` → **TP**
- `c-026` (`"Backend service refusing connections across regions"`): gold = `outage`, predicted = `bug` → **FN**
- All other 14 `dev` tickets: gold ≠ `outage`, predicted ≠ `outage` → **TN** (0 FP)

Totals: **TP = 2, FP = 0, FN = 1**
- **Precision** = `TP / (TP + FP)` = `2 / (2 + 0)` = **`1.00`**
- **Recall** = `TP / (TP + FN)` = `2 / (2 + 1)` = `2/3` ≈ **`0.67`**
- **F1** = `2 * TP / (2 * TP + FP + FN)` = `4 / (4 + 0 + 1)` = `4/5` = **`0.80`**

Matches `classification_report` (`1.00 / 0.67 / 0.80`, support `3`).

---

## 4. Minority-Class Example & What Aggregate Accuracy Hides

- **Why aggregate accuracy misleads:** In `majority`, overall accuracy is `0.18` (all 3 `bug` tickets correct), which hides that **4 out of 5 classes (`auth`, `network`, `outage`, `storage`) have `0.00` recall and `0.00` F1**. Even in `ml` (`0.24` accuracy), `bug` and `outage`—the minority class in `train` (`8/51`)—both get `0.00` F1.
- **Concrete minority-class (`outage`) miss:** `c-004` (`"Connection Refused"`), `c-025` (`"All API requests get connection refused"`), and `c-026` (`"Backend service refusing connections across regions"`) are all missed (`0/3`) by both `majority` (predicts `bug`) and `ml` (predicts `network`), because `fam-conn-refused` was held out of `train` by the family-safe split and bag-of-words TF-IDF had too few shared tokens (`51` training samples) to generalize across unseen phrasing.

---

## 5. Largest Harmful Error

- **Case:** `c-026` (`fam-conn-refused`, gold = `outage`, title = `"Backend service refusing connections across regions"`).
- **Predictions:** `majority` → `bug`, `word_rule` → `bug` (fallback), `ml` → `network`.
- **Why it is harmful:** A multi-region **outage** is a P0/incident-response ticket. Routing it to `bug` (normal engineering backlog) or `network` delays incident escalation.
- **Root cause in `word_rule`:** The rule checked `"refused" in t`, which missed `"refusing"` in `c-026` and fell back to `"bug"`.

---

## 6. Justified Baseline Choice for Week 3

- **Chosen Week 2 baseline:** **`word_rule`** (`0.71` accuracy, `0.74` macro F1).
- **Why (revised in own words):** On this small family-split dataset (`51` train, `17` dev), TF-IDF + Logistic Regression effectively overfits to the exact vocabulary seen in `train` and fails on unseen words/families in `dev` (`0.24` accuracy, `0.19` macro F1). `word_rule` (`0.71` accuracy, `0.74` macro F1) is a targeted domain-vocabulary heuristic that generalizes better for now, though it still breaks down on synonyms and edge phrasing (`"refusing"` in `c-026`, `"2FA OTP"` in `c-024`).
- **What Week 3 must beat:** Any local LLM adapter in Week 3 should beat **`0.74` macro F1** (and fix `word_rule`'s weak `0.20` recall on `auth`—e.g. `c-011` `"Reset email delayed"`, `c-023` `"Two factor code rejected"`, `c-024` `"2FA OTP says invalid after phone switch"`—and `c-026` `"refusing"`).
