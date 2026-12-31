# Smithy4s — agent-optimised Nift migration (Round 2)

**Operation Imagineering · unofficial Nift Labs experiment · Nift v4.24.0**  
Not affiliated with, authorised by, sponsored by or endorsed by Smithy4s or any related company or foundation.

## Pinned inputs and licences

- Upstream: https://github.com/disneystreaming/smithy4s @ `fb8f0872ed39c72bbb632c4be1275e8f7ed15c2c` (series/0.19 docs build (SMITHY4S_VERSION=0.19.0))
- Stack: sbt/mdoc + Docusaurus documentation
- Licences: TOST-1.0 upstream; experiment tooling Apache-2.0
- See `ATTRIBUTION.md`, `upstream-provenance.json`, `LICENSE` and (for Disney) `CONTENT-NOT-PUBLISHED.md`.

## Architecture (agent-optimised)

Same source/compiled separation and incremental rendering published through one compact docs template with a ~6 KB vanilla sidebar/tabs/search/theme script and no Docusaurus runtime.

Pipeline: **Authored Markdown/MDX directly + retained validated mdoc compiled examples (only when executable blocks change) -> incremental conversion -> Nift incremental publication**

Nift v4.24.0 remains the publication/dependency layer; no Nift core modifications were made. Round 1 commits and historical benchmark/verification results remain in git history and the campaign report.

## Round 2 changes

- Ordinary authored docs and prose-only edits in compiled docs no longer invoke sbt/mdoc: prose edits reuse validated compiled code blocks and publish in ~0.55–0.7 s; no-change ~0.07–0.12 s; template edit ~0.15–0.23 s.
- Executable mdoc block or Smithy/Scala dependency changes invalidate the compiled cache and are rejected with `mdoc-refresh-required` rather than silently publishing stale examples; selective mdoc refresh remains the external compilation stage.
- Cold publication without mdoc recompilation is ~5.5 s (down from ~90 s warm / 307 s cold mdoc); prepared-input full publication is ~0.15–0.23 s.

## Verified results

- Site verification: **0 issues**; route parity 69 / 69; content mismatches 0; links/anchors issues 0.
- Site negative controls: 5/5 detected; clean after restore: True.
- Round 2 incremental correctness: byte-identical A→B→A restoration, add/delete cleanup, missing-output repair, template round-trip, search/nav consistency and clean-build equivalence verified; stale cache/API/search/nav negative controls detected (see `verification/round2-tests.json` and campaign evidence).

Structured reports: `verification/verify-site.json`, `verification/verify-api.json`, `verification/negative-site.json`, `verification/round2-tests.json`; benchmarks: `benchmarks/results.json`.

## Round 2 measured performance (prepared-input workload definitions in campaign report)

- cold source to site seconds: **5.482 s (n=3; range 5.430–5.507)**
- prepared input full seconds: **0.148 s (n=3; range 0.145–0.149)**
- settled no change seconds: **0.112 s (n=10; range 0.108–0.118)**
- ordinary doc edit seconds: **0.559 s (n=5; range 0.552–0.573)**
- compiled doc prose edit seconds: **0.691 s (n=5; range 0.668–0.694)**
- template edit seconds: **0.147 s (n=5; range 0.144–0.154)**
- add document seconds: **0.568 s (n=3; range 0.558–0.568)**
- delete document seconds: **0.499 s (n=3; range 0.490–0.504)**
- compiled example edit invalidation seconds: **0.098 s (n=2; range 0.080–0.116)**

Full sample arrays and rebuilt-page counts are in `benchmarks/results.json`; all numbers are direct wall-clock measurements on the single benchmark host unless explicitly qualified. No-change invocations use Nift's incremental `nift build` (not `--all`) and rebuild exactly zero pages.

## Reproduce

```sh
# Acquire pinned upstream sources/toolchain as described in investigation/BASELINE.md
# Round 2 preparation/publish entry points:
#   Newton:   scripts/prepare2.py / scripts/publish.py
#   OpenUSD:  scripts/prepare2.py / scripts/publish.py (guide sources + normalized Doxygen API JSON)
#   Disney:   agent scripts/prepare.py + scripts/publish.py; faithful scripts/publish.mjs (npm install first)
#   Smithy4s: scripts/prepare2.py / scripts/publish.py (source/raw + validated source/mdoc cache)
#   MaterialX:scripts/prepare2.py / scripts/publish.py (website source + docs Markdown + normalized Doxygen JSON)
# Verify against freshly frozen upstream baselines; raw benchmark and correctness evidence is in benchmarks/ and verification/.
```

Generated contexts/outputs, dependencies and large upstream checkouts are intentionally omitted from this repository. Disney upstream content, policy text, hero image, React source and catalogue data are excluded from public repositories pending permission.

## Known limitations and divergences

- Round 2 targets are engineering objectives, not hard certification requirements; measured values above are reported honestly including any misses (see report for target comparison).
- Expensive upstream generators remain required for the work they uniquely own: Doxygen for C++ parsing, sbt/mdoc for executable Scala examples when their source changes, Python/Warp introspection provenance for Newton's API model, and notebook execution when code/dependencies change. Sphinx/Eleventy/Next.js runtime publication was removed.
- Newton notebooks: a cache-empty publication must execute notebooks (measured execution ~268 s on CPU-only host); valid retained outputs or code-unchanged prose edits do not execute notebooks. The retained Python/Warp API model is an authoritative validated extraction rather than a fresh Sphinx autodoc run.
- Smithy4s compiled example edits require selective mdoc refresh (external sbt/mdoc stage); stale compiled examples are rejected until refreshed.
- OpenUSD full Doxygen baseline timing predates the final +131 markdown documentation pages (+2%); full-pipeline figure is qualified. Doxygen graph/source auxiliary pages are replaced by structured links.
- Verification is exhaustive for canonical routes/content/API inventories and sampled for browser/axe accessibility; sampled checks are not full WCAG certification.
- Detailed per-project limitations are retained in `investigation/KNOWN-DIVERGENCES.md` and the campaign report.

## Licence

Experiment tooling, templates and scripts: Apache-2.0. Upstream content remains under upstream terms/notices; see `ATTRIBUTION.md`.
## Round 3 — Industrialised engineering

Round 3 keeps certified Nift v4.24.0 and focuses on dependency-aware caching, avoiding whole-corpus rewrites, and independent verification. Full current-only results and honest target misses are in [`benchmarks/round3-results.json`](benchmarks/round3-results.json).

- Changes: Round 2 validated compiled-mdoc cache retained. Selective mdoc adapter was designed but not completed/benchmarked in this pass; executable Scala example edits still require sbt/mdoc. This is reported as an explicit Round 3 miss.
- Prepared-input publication: **0.15 s**, target 0.1 s
- Settled no-change publication: **0.11 s**, target 0.075 s
- Ordinary guide/content edit: **0.56 s**, target 0.25 s

- Verification: site 0 issues across 69 routes; API: n/a; negative controls: site 5/5.
- v4.25 native task-runner evaluation is blocked: the candidate is not officially published/tagged (`published: false`); headline measurements use certified v4.24.0.
- Round 1 and Round 2 history is preserved via repository tags `round1` and `round2`.
## Round 4 — Final engineering round

Round 4 repairs the published report layout/graphic/benchmark provenance, completes selective mdoc and Newton API/notebook workflows, evaluates released Nift v4.25 tasks, and records final paired measurements.

- Final paired results for this variant: `{"prepared": 0.2, "noop": 0.15, "edit": 0.85}` (full raw samples/CIs/RSS in `benchmarks/round4-results.json`).
- Selective mdoc adapter (`scripts/selective_mdoc.py`) implemented: persistent sbt server reuse, staged subset compilation, fail-closed validation; warm valid edit adapter 7.5–8.6 s / publish 10.95 s; invalid example rejected; link hygiene disabled for selective subset (full mdoc fallback).
- v4.25.0 released and verified; task-runner evaluation evidence in `benchmarks/v425-eval-results.json` / `benchmarks/v425-release.json`.
- Round 1, Round 2 and Round 3 history preserved via tags `round1`, `round2`, `round3`.
## Round 5 — Optimisation, correctness closure and production readiness

Round 5 closes correctness gaps, implements faithful OpenUSD pre-rendering and selective Smithy link hygiene, restores OpenUSD canonical corpus coverage, evaluates production v4.25 shared-cache tasks, and publishes fresh complete cold and 10-repetition paired benchmarks.

- Final v4.25 paired medians for this variant: `{"prepared": 0.155, "noop": 0.14, "edit": 0.765}` (raw samples/CIs/RSS in `benchmarks/round5-results.json`; summary in `benchmarks/round5-summary.json`).
- Independent selective link-hygiene checker added (cross-document links and heading anchors; all docs pass, broken links/anchors rejected); validated-mdoc cached cold 7.24 s; full mdoc cold not freshly measured.
- Round 1–4 history preserved via tags `round1`, `round2`, `round3`, `round4`.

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
