# Round 9 — engineering, certification and task caching

Compact durable execution evidence for Round 9 is in `benchmarks/round9-results.json` and `verification/round9-*.json`; campaign-wide raw evidence is in the Operation Imagineering campaign `evidence/round9/` directory.

## Round 9 changes and results
- Parallel cold document rendering in `scripts/prepare2.py` (fork pool returns complete route records); output byte-identical to sequential. Clean validated-cache publication: **2.04 s agent / 2.15 s faithful** (target <3 s met).
- `scripts/complete_pipeline.py` resets persistent sbt server settings before full mdoc, validates all 80 files, syncs compiled cache and publishes. Fresh cold full sbt/mdoc measured **269.86 s** + publication → ~272 s (target <180 s missed; dependency Scala compilation dominates). Warm persistent server full mdoc **66.0 s** (80 files, 0 errors; complete with publish 68.25 s).
- Dependency-aware selective refresh: valid single-document refresh 2.45 s; invalid executable example fails closed in 3.77 s with 0 compiled cache files. Fresh full compile against pinned upstream verified 67/67 normalized docs equal (JVM identity hashes normalized; 11 raw files differ only in identity hashes/known nondeterminism).
- Fresh verification: 69 pages, 0 site issues, 5/5 site negative controls, 9/9 incremental/mutation checks, task cache corruption recovery and cross-machine restore verified.

## Task runner (Nift v4.25.0)
`stage-external-inputs` (where required) runs uncached and content-hashes every external source tree, toolchain identity and environment value into `.task-inputs.json`, which is a declared input of the cached `publish` task. External edits with preserved mtimes therefore invalidate publication; reverting restores the prior cache hit. Cache schema version is recorded in `verification/task-cache-schema.json`. Where no external inputs exist, local authored sources, scripts, templates, schema file and toolchains are declared directly.

Tested: clean execution, unchanged up-to-date, deleted-output restoration, local-state loss restoration, preserved-mtime input change and revert, corrupt cache object detection (`cache verify` fails) with `cache-corrupt` fallback execution and correct output, relocated worktree cache reuse, and (for selected small variants) cross-machine restoration on a second Linux host with matching toolchain identity. Cache stores remain local under `.nift/task-cache/`; no external mutable deployment state is cached.
