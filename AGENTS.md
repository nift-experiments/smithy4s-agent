# AGENTS.md — Smithy4s (agent, Round 2)

Unofficial Nift Labs experiment. Read `README.md`, `MIGRATION.md`, `HANDOVER.md`, `ATTRIBUTION.md`, `investigation/` before changes.

Rules:
- Use certified Nift v4.24.0; never modify Nift core; no upstream maintainer contact.
- Preserve route/content/API parity verification and negative controls; run verification against freshly frozen upstream baselines.
- Keep Authoritative extraction stages honest: Doxygen for C++ API, mdoc for executable Scala examples, notebook execution when code/dependency fingerprints change, retained validated Newton API model provenance.
- Preserve excluded Disney restrictions; do not add upstream policy/page text, hero image, React source or catalogue snapshot to public repos.
- Use incremental `nift build` for no-change checks; never report `nift build --all` as a no-op.
- Update benchmarks/verification and HANDOVER when changing pipeline/model correctness.
