# rag-grounded-gate

A deterministic check that tells you whether a RAG answer is backed by the chunks it was
given, with no second model grading the first.

## Honesty Statement

Every number under Results comes from the selftest and the nine fixtures in this repo, and
`make regen` rebuilds that block from the code. No model is called and no private-corpus result
is claimed. See Limitations.

## The problem

A RAG system that answers from your documents can still invent text, cite a passage that is not
there, or answer when retrieval came back empty. The common fix is an LLM judge, which gives an
opinion that can change between runs and cannot be replayed. This gate replaces the opinion with
a decision procedure that returns a recorded exit code. An answer passes only when every cited
span appears verbatim in a retrieved chunk, the cited chunks are hash-pinned, the source floor
and attribution ratio hold, the chunks are fresh, and the answer abstains on empty retrieval.

* Deterministic: the same inputs give the same verdict and exit code. Only the `checked_at`
  timestamp in the verdict JSON changes between runs. No sampling, no model call.
* Offline: the process makes no outbound connection. It does print your data back: the verdict
  JSON embeds cited span text verbatim in failure details, with chunk ids and chunk SHA-256s.
  Treat the verdict output as being as sensitive as the answers it judges.
* Self-proving: `--selftest` builds its own fixtures in a temp directory and asserts every
  check, so a fresh clone needs no data.

## Reproduce in one command

```bash
git clone https://github.com/mpuodziukas-labs/rag-grounded-gate
cd rag-grounded-gate
make test        # selftest plus every fixture row; Python 3 standard library only
```

Other targets: `make mutants` plants breaks in a copy of the gate and requires the tests to
catch each one; `make regen` rebuilds the results block below and `SHA256SUMS` from the code.
[SPEC.md](SPEC.md) lists each behaviour with the command that proves it.

## Results

Produced by `make regen`; do not edit by hand. CI fails if the block differs from the output.

<!-- regen:start -->
| fixture | expected exit | gate exit | failing checks |
|---|---|---|---|
| `01-valid` | 0 | 0 | none |
| `02-empty-retrieval-abstain` | 0 | 0 | none |
| `03-empty-retrieval-answered` | 1 | 1 | abstain_on_empty |
| `04-span-mismatch` | 1 | 1 | citation_span, attribution_ratio |
| `05-sha-unpinned` | 1 | 1 | sha_pin |
| `06-source-floor-one-source` | 1 | 1 | source_floor |
| `07-stale-chunk-no-flag` | 1 | 1 | freshness |
| `08-attribution-ratio-low` | 1 | 1 | attribution_ratio |
| `09-schema-missing-field` | 2 | 2 | schema |

| measure | result |
|---|---|
| gate exit matches expected, fixtures | 9/9 |
| baseline `accept every answer` matches expected, fixtures | 2/9 |
| built-in selftest assertions | 32/32 |
| planted breaks caught by selftest plus fixtures | 8/8 |
<!-- regen:end -->

The baseline row is a gate that accepts every answer. It matches the expected exit only on the
fixtures that are meant to pass, which is why the gate is judged on the failing fixtures, not on
the passing ones. Long-form commands for each fixture are in [FIXTURE-TABLE.md](FIXTURE-TABLE.md).

## Usage

`./rag-grounded-gate check <answer.json> <chunks_dir> [--source-min N] [--ttl N] [--attr-min F]`
prints a verdict JSON to stdout and returns one of three exit codes:

| exit code | meaning |
|---|---|
| `0` | grounded: every check passed, or a correct abstention on empty retrieval |
| `1` | ungrounded: a groundedness check failed (bad span, unpinned hash, low attribution, stale chunk, abstention violated, or source floor not met) |
| `2` | malformed input or bad invocation: unparseable or schema-invalid answer, missing or invalid chunk metadata, or a rejected argument |

There are seven checks: `schema`, `abstain_on_empty`, `citation_span`, `sha_pin`,
`source_floor`, `freshness`, `attribution_ratio`. Defaults are `--ttl 604800` (7 days),
`--source-min 2` (distinct source URLs) and `--attr-min 0.9` (share of answer sentences that carry
a verified citation). `answer.schema.json` is a standalone JSON Schema (draft 2020-12) for the
answer file, so a consumer can pre-validate without running the tool. The schema and the gate's
own `check_schema()` are deliberately not identical; the schema's descriptions say where they
diverge.

A failure can cascade into a second check: the bad span in `04-span-mismatch` also lowers the
attribution ratio, and the results table records that as-is.

## Design decisions and trade-offs

* Verbatim substring instead of semantic matching. A raw substring test is auditable and cannot
  be argued with, but a faithful paraphrase fails it. Fixture 04 is that case on purpose. The
  gate is a fail-closed floor, not a replacement for review of paraphrase-heavy answers.
* Hash-pinned chunks. The answer must carry the SHA-256 of every chunk it cites, so a chunk that
  changed after retrieval cannot silently back an old answer. Cost: the producer must record
  hashes at retrieval time.
* Source floor counts distinct URLs, not distinct hashes. Two chunks from one document are one
  source. Cost: a long single-source answer needs `--source-min 1`.
* Abstention is the exact literal `insufficient context`. Any other refusal wording counts as an
  answer, so abstention stays machine-checkable. Cost: producers must emit that string.
* Exit codes carry the verdict (0, 1, 2), so the gate drops into a pipeline step or a pre-merge
  check with no parser. `2` is kept apart from `1` so a malformed input is never mistaken for a
  clean ungrounded verdict.
* Standard library only, no network, no model. Cost: no entailment, no contradiction detection.

## Limitations

* Span matching is byte-exact: case and Unicode normalization (NFC vs NFD) are not folded, so an
  otherwise-correct citation can be marked ungrounded on that basis alone.
* Sentence boundaries for the attribution ratio come from a naive `[.!?]` regex. Numbers,
  abbreviations and ellipses can shift the ratio.
* `chunk_id` is restricted to a safe character set and cannot escape `chunks_dir`, but the gate
  follows symlinks placed inside `chunks_dir`; treat that directory as trusted and local.
* Chunk files are read whole; there is no maximum chunk size.
* There is no semantic entailment check and no cross-chunk contradiction detection.
* An answer with no sentence content has an attribution denominator of zero, reported as `0/0`,
  and is scored grounded as long as its citations verify. The gate checks that what an answer
  asserts is cited, not that it asserts anything.
* The `canary` and `negcontrol` subcommands check that a set of answers all abstain. They are
  covered by the selftest only. No private-corpus results are claimed here.
* The results above come from nine small fixtures. They show behaviour on well-formed input, not
  accuracy on your corpus; point the gate at your own chunk store to learn that.

## License

MIT. See [LICENSE](LICENSE).
