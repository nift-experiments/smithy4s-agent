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

## Round 5.2 — Final housekeeping and certification integrity

- Report editorial reconciliation and strengthened consistency checker: structured `data-measurement` identifiers validate 30 paired measurements, output sizes, cold/cached IDs, canonical counts, negative controls, stale-text exclusion and architecture spacing; 6/6 checker negative controls detected.
- Benchmark harness strictness updated: no-change requires explicitly `rebuilt == 0`; Round 5.1 raw audit confirmed all no-change rebuilt counts were 0 and prepared counts matched expected pages; edit baseline-settling qualification documented.
- Newton bounded investigation: 268 s vs 370 s notebook observation attributed to CPU contention with concurrent Sphinx -j4 API extraction on the same 4-vCPU host, not a source/workload regression; deeper notebook parallelism/Warp caching remains optional specialist work. See `benchmarks/round52-investigation.json`.
- OpenUSD/Newton v4.25 external-source wrapper tasks are explicitly marked experimental; caching is not production-certified until external documentation/source inputs are declared via project-relative manifests/hash-stamps.
- Round 5.1 measurements retained with statistical/qualification notes; historical round tags preserved; normal commit only.

## Round 6 — Optimisation and measurement campaign

- OpenUSD parallel XML extraction: cold 43.36 s → 15.84 s (2.74×), byte-identical 6,620-compound canonical output; direct complete cache-empty pipeline 106.42 s → 79.65 s. Doxygen NUM_PROC_THREADS=4 attempt 42.15 → 32.54 s rejected (5 compound IDs/36 pages changed).
- Newton notebook worker architecture implemented (`--notebook-workers`, opt-in): warm Warp-cache execution 96.32 s (1 worker) → 84.14 s (2 workers); Warp kernel cache reuse 357.08 s cold → 96.32 s warm; direct complete cold pipeline with workers=2 measured 334.47 s wall (vs 380.72 s prior estimate). Notebook/Sphinx contention observed.
- Smithy4s complete cold sbt/mdoc measured 350.08 s + publication 8.19 s = 358.27 s (80 files, 0 errors); no unsafe optimisation retained.
- MaterialX complete Doxygen-to-site not measured; invalid Doxygen config attempt recorded, no value substituted.
- Round 6 evidence in `benchmarks/{results.json,optimisation-comparison.json}`; task-cache external-source safety remains an explicit limitation.

## Round 7 — Specialist pipeline optimisation, reproducibility and certification

- Actual Round 6 implementation scripts are now published in the four affected repositories (Newton `prepare2.py`/`publish.py` notebook workers; OpenUSD `doxygen_extract.py` parallel extraction and `api_build2.py`), verified from fresh `git clone` of GitHub and `py_compile`.
- MaterialX valid complete cache-empty pipeline established: faithful 6.39 s / agent 6.43 s wall (Doxygen ~1.85 s + extraction 0.53 s + publication ~4.0 s; 324 compounds / 326 XML; target <10 s met).
- Retained Round 6 specialist results: OpenUSD complete 79.65 s (parallel extraction 15.84 s vs 43.36 s); Newton complete 334.47 s; Smithy4s complete stages 358.27 s; prepared/no-op/edit Round 5.1 values retained and labelled.
- Fresh ten-variant certification, safe external-input v4.25 caching, full cache corruption/portability and some structural mutation tests remain open; report and checker updated to distinguish fresh vs retained evidence.

## Round 8 — Specialist pipeline and certification status

- OpenUSD extraction measured 8.57 s on an 8-vCPU/16 GiB host (target <10 s met; hardware-qualified; 4-vCPU 15.84 s retained). Parallel API body generation rejected after ~4.8 GB RSS amplification with 2 workers; sequential path restored (jobs=1).
- OpenUSD public repos updated with safe sequential api_build2; MaterialX public repos now include `scripts/complete_pipeline.py` (CMake-equivalent Doxygen input; 324 compounds; complete 6.43 s agent / 6.39 s faithful).
- Round 8 attempted scheduling/memory/correctness work; fresh ten-variant certification, Newton scientific numerical equivalence, safe external-input v4.25 caching, cache corruption/portability and deeper Smithy optimisation remain outstanding.
- Round 8 evidence: `benchmarks/{results.json,linode-cleanup.json}`.
