# HANDOVER — Smithy4s (agent, Round 2)

Read `README.md`, `MIGRATION.md`, `ATTRIBUTION.md`, `investigation/` and `verification/` first. Nift v4.24.0 is the certified publication binary; do not modify Nift core.

- Upstream pinned at fb8f0872ed39c72bbb632c4be1275e8f7ed15c2c (series/0.19 docs build (SMITHY4S_VERSION=0.19.0)).
- Round 2 entry points: `scripts/prepare2.py`, `scripts/publish.py` (Disney faithful: `scripts/publish.mjs`), plus `scripts/r2doc.py`/`r2lib.py` (Newton: `notebook_render.py`).
- Verification: `verification/verify_sites.py`, `verify_api.py`, `site_negative_controls.py`, `round2-tests.json`; updates must preserve byte-identical clean-vs-incremental equivalence and stale-cache rejection.
- Benchmarks: `benchmarks/results.json` (Round 2) and campaign report; raw Round 1 evidence is historical in the report.
- Security/licensing: never publish excluded Disney content; never print or commit Linode tokens/keys.
- Remaining limitations: see README and report; no blocking TODO.

## Round 5.1 — Final certification and closure

- Corrected benchmark harness: output HTML, Nift publication state and search index removed before every prepared-input observation; rebuilt-page counts verified for every observation; settled no-change required zero rebuilt pages; ABBA 10-repetition ordering with high-resolution monotonic timing.
- Certified v4.25.0 medians for this variant: `{"prepared": 0.1817, "noop": 0.1477, "edit": 0.7644}` (raw samples, 95% CIs, RSS and rebuilt counts in `benchmarks/round51-bench.json`).
- Round 5 mixed-state prepared-input values are withdrawn; historical evidence remains available in repository history/tags.
- Round 5.1 uses ordinary commits; tags `round1`–`round5` preserve prior revisions.
