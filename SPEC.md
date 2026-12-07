# SPEC

One row per behaviour. Each command runs from the repo root, offline, Python 3 standard library only.
Fixture rows print a verdict JSON; the exit code is the claim.

| behaviour | command |
|---|---|
| Whole suite passes: selftest plus every fixture row | `make test` |
| The selftest asserts its own count and fails if it shrinks | `bash REPRO.sh` |
| A grounded answer exits 0 | `python3 rag-grounded-gate check fixtures/01-valid/answer.json fixtures/01-valid/chunks` |
| A correct abstention on empty retrieval exits 0 | `python3 rag-grounded-gate check fixtures/02-empty-retrieval-abstain/answer.json fixtures/02-empty-retrieval-abstain/chunks` |
| An answer on empty retrieval exits 1 (abstain_on_empty) | `python3 rag-grounded-gate check fixtures/03-empty-retrieval-answered/answer.json fixtures/03-empty-retrieval-answered/chunks` |
| A span that is not verbatim in its chunk exits 1 (citation_span) | `python3 rag-grounded-gate check fixtures/04-span-mismatch/answer.json fixtures/04-span-mismatch/chunks` |
| A cited chunk whose hash is not pinned exits 1 (sha_pin) | `python3 rag-grounded-gate check fixtures/05-sha-unpinned/answer.json fixtures/05-sha-unpinned/chunks` |
| Fewer distinct source URLs than the floor exits 1 (source_floor) | `python3 rag-grounded-gate check fixtures/06-source-floor-one-source/answer.json fixtures/06-source-floor-one-source/chunks` |
| A stale chunk without the stale flag exits 1 (freshness) | `python3 rag-grounded-gate check fixtures/07-stale-chunk-no-flag/answer.json fixtures/07-stale-chunk-no-flag/chunks` |
| Too few cited sentences exits 1 (attribution_ratio) | `python3 rag-grounded-gate check fixtures/08-attribution-ratio-low/answer.json fixtures/08-attribution-ratio-low/chunks` |
| A schema-invalid answer exits 2, never 1 | `python3 rag-grounded-gate check fixtures/09-schema-missing-field/answer.json fixtures/09-schema-missing-field/chunks` |
| Same input gives the same verdict apart from checked_at | `python3 rag-grounded-gate --selftest` |
| Planted breaks in a copy of the gate are all caught | `make mutants` |
| The README results block and SHA256SUMS match the code | `make regen` |
| The gate prints its version | `python3 rag-grounded-gate --version` |
