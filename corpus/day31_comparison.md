# Day 31 · Chunking Strategy Comparison

Tokenizer: `sentence-transformers/all-MiniLM-L6-v2` (WordPiece, `no_padding()`, `no_truncation()`, hard limit 256 tokens including `[CLS]`, `[SEP]`, and heading prefix).

## Corpus-Wide Comparison (40 Extracted Documents)

| Strategy | Settings (`max_tokens`, `overlap`) | Total Chunks | Min Tokens | Max Tokens | Over Limit |
|---|---:|---:|---:|---:|---:|
| `heading` | `(256, 0)` | 1,041 | 7 | 256 | 0 |
| `token_80` | `(80, 16)` | 3,408 | 16 | 80 | 0 |
| `token_160` | `(160, 32)` | 1,642 | 16 | 160 | 0 |

### Tokenizer Boundary Finding
Initially, ~1% of chunks landed 1–2 tokens over `max_tokens` (`heading`: 5, `token_80`: 44, `token_160`: 14) due to WordPiece re-tokenization at sliced subword boundaries. Adding a trim-by-1 loop (`while token_count > max_tokens`) plus `start = max(end - overlap, start + 1)` brought over-limit chunks to **0** across all 6,091 emitted chunks with zero skipped tokens.

## Concrete Broken-Boundary Case (Spring Boot Startup Failure)

Tested in `test_chunker.py::test_boundary_breaks_answer` on a ~105-token Spring Boot runbook passage where the exception (`NoSuchBeanDefinitionException` for `OrderRepository`) appears at the start and the root cause/fix (`@Repository` / `@ComponentScan`) appears at the end:

- **`token_80` (80 / 16): BROKEN** — splits the passage across two chunks so no single chunk contains both `NoSuchBeanDefinitionException` and `@Repository`. A retriever returning only the exception chunk would miss the fix.
- **`token_160` (160 / 32): PRESERVED** — keeps both the exception and the `@Repository` fix inside a single chunk.
- **`heading` (256 / 0): PRESERVED** — keeps the entire runbook section intact in one chunk while still capping longer Wikipedia sections at 256 tokens.

## Choice Carried Forward to Day 32 (BM25)
Use **`heading` (`max_tokens=256, overlap=0`)** (exported to `corpus/chunks_heading.jsonl`) as the primary chunking strategy for Day 32 lexical search because it keeps coherent sections intact, preserves cause-and-fix pairs without excessive fragmentation (1,041 vs 3,408 chunks), and strictly obeys MiniLM's 256-token limit.
