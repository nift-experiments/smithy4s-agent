# AGENTS.md — Smithy4s (agent, Round 2)

Unofficial Nift Labs experiment. Read `README.md`, `MIGRATION.md`, `HANDOVER.md`, `ATTRIBUTION.md`, `investigation/` before changes.

Rules:
- Use certified Nift v4.24.0; never modify Nift core; no upstream maintainer contact.
- Preserve route/content/API parity verification and negative controls; run verification against freshly frozen upstream baselines.
- Keep Authoritative extraction stages honest: Doxygen for C++ API, mdoc for executable Scala examples, notebook execution when code/dependency fingerprints change, retained validated Newton API model provenance.
- Preserve excluded Disney restrictions; do not add upstream policy/page text, hero image, React source or catalogue snapshot to public repos.
- Use incremental `nift build` for no-change checks; never report `nift build --all` as a no-op.
- Update benchmarks/verification and HANDOVER when changing pipeline/model correctness.

## Round 5.1 — Final certification and closure

- Corrected benchmark harness: output HTML, Nift publication state and search index removed before every prepared-input observation; rebuilt-page counts verified for every observation; settled no-change required zero rebuilt pages; ABBA 10-repetition ordering with high-resolution monotonic timing.
- Certified v4.25.0 medians for this variant: `{"prepared": 0.1817, "noop": 0.1477, "edit": 0.7644}` (raw samples, 95% CIs, RSS and rebuilt counts in `benchmarks/round51-bench.json`).
- Round 5 mixed-state prepared-input values are withdrawn; historical evidence remains available in repository history/tags.
- Round 5.1 uses ordinary commits; tags `round1`–`round5` preserve prior revisions.
