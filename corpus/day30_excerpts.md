# Day 30 · Extraction Before/After Excerpts & Reconciliation

## 1. Reconciliation Summary

| Run | Total inputs | Extracted | Deduplicated | Failed | Check (`E + D + F == Total`) |
|---|---:|---:|---:|---:|---|
| Real corpus (`corpus/manifest.jsonl` → `corpus/ingest_report.json`) | 40 | 40 | 0 | 0 | `40 + 0 + 0 == 40` |
| Fault-injection test (`test_ingest.py::test_ingest_handles_corrupt_and_missing`) | 3 | 1 | 0 | 2 (`UnicodeDecodeError`, `FileNotFoundError`) | `1 + 0 + 2 == 3` |
| Cross-tenant dedup test (`test_ingest.py::test_ingest_marks_cross_tenant_duplicate_preserving_ownership`) | 2 | 1 | 1 (`doc-2` → `duplicate_of: "doc-1"`, both tenants/owners kept in `extracted.jsonl`) | 0 | `1 + 1 + 0 == 2` |

---

## 2. Normal Page Excerpt — `wiki-cache_invalidation`

- **Traceable metadata:** `source_id: "wiki-cache_invalidation"`, `tenant: "beta_eng"`, `owner: "eng-docs"`, `version: "1188797099"`

### Before (`corpus/raw/wiki_cache_invalidation.txt`)
```text
== Explicit invalidation ==
Cache invalidation can be used to push new content to a client...

=== Methods ===
There are three specific methods to invalidate a cache, but not all caching proxies support these methods.

==== Purge ====
Removes content from caching proxy immediately. When the client requests the data again...
...
== References ==
```

### After (`corpus/extracted.jsonl` — 8 sections, `== References ==` removed)
- `["Explicit invalidation", "Methods"]`: `"There are three specific methods to invalidate a cache, but not all caching proxies support these methods."`
- `["Explicit invalidation", "Methods", "Purge"]`: `"Removes content from caching proxy immediately. When the client requests the data again..."`
- `["Explicit invalidation", "Methods", "Refresh"]`: `"Fetches requested content from the application, even if cached content is available..."`
- `["Explicit invalidation", "Methods", "Ban"]`: `"A reference to the cached content is added to a blacklist (or ban list)..."`
- Boilerplate `== References ==` stripped.

---

## 3. Tricky Page with Repeated Headings — `wiki-matter_wave`

- **Traceable metadata:** `source_id: "wiki-matter_wave"`, `tenant: "acme_science"`, `owner: "science-editorial"`, `version: "1385826631"`

### Before (`corpus/raw/wiki_matter_wave.txt`)
Contains three repeated subheadings (`Electrons`, `Neutrons`, `Molecules`) under two different parent sections (`History` → `Experimental confirmation` and `Applications of matter waves`), followed by trailing boilerplate navigation (`== See also ==`, `== References ==`, `== Further reading ==`, `== External links ==`).

### After (`corpus/extracted.jsonl` — 25 sections, trailing navigation stripped)
Repeated headings remain unambiguously distinguishable by their full `heading_path`:
- `["History", "Experimental confirmation", "Electrons"]`: `"In 1927 at Bell Labs, Clinton Davisson and Lester Germer fired slow-moving electrons at a crystalline nickel target..."`
- `["Applications of matter waves", "Electrons"]`: `"Electron diffraction patterns emerge when energetic electrons reflect or penetrate ordered solids..."`
- `["History", "Experimental confirmation", "Neutrons"]` vs. `["Applications of matter waves", "Neutrons"]`
- `["History", "Experimental confirmation", "Molecules"]` vs. `["Applications of matter waves", "Molecules"]`
- Trailing `See also`, `References`, `Further reading`, and `External links` sections stripped.
