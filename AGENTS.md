# AGENTS.md — Smithy4s (agent)

This is an unofficial Nift Labs experiment, not an upstream project. Read `README.md`, `MIGRATION.md`, `HANDOVER.md`, `ATTRIBUTION.md` and `investigation/` before changes.

## Project-specific rules

- Use Nift v4.24.0 or a compatible certified release. Never modify Nift core.
- Keep upstream content and licence notices intact; do not re-add excluded restricted content (Disney policy text/image/data/react source).
- Keep the complete upstream preparation stage (Sphinx, Doxygen, sbt/mdoc, frozen GitHub data) equivalent to the certified pipeline; do not benchmark Nift rendering alone against an upstream end-to-end pipeline.
- Run the verification scripts against a freshly generated upstream baseline before publishing; keep negative controls and raw benchmark evidence.
- Maintain `investigation/STATUS.md`, `KNOWN-DIVERGENCES.md` and `HANDOVER.md` when updating measurements or routes.
- Large upstream checkouts (OpenUSD/Newton), dependency trees, generated contexts and outputs are untracked/regenerated.
