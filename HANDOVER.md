# HANDOVER — Smithy4s (agent)

State: migration implemented, built, verified and benchmarked for Operation Imagineering (Nift v4.24.0). See `README.md` for key numbers and `verification/` for raw reports.

- Upstream pinned revision: `fb8f0872ed39c72bbb632c4be1275e8f7ed15c2c` (series/0.19 docs build (SMITHY4S_VERSION=0.19.0)).
- Rebuild locally: acquire pinned upstream sources/toolchain as described in `investigation/BASELINE.md`, run `scripts/prepare.py` with local paths, then `nift build --all`.
- Do not commit generated contexts, outputs, dependency trees or upstream restricted content (Disney).
- Verification: rerun `verification/verify_sites.py`/`verify_api.py` against a freshly frozen upstream baseline; negative controls are reproducible with `verification/site_negative_controls.py`.
- Host evidence was collected on a single inexpensive CPU-only Linode and deleted after collection; raw benchmark JSON is committed in `benchmarks/results.json`.
- Remaining work / deferred items: see `investigation/KNOWN-DIVERGENCES.md` and limitations in `README.md`. No Nift core changes were requested.
