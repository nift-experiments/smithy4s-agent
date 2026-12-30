# Baseline

- Upstream project: Smithy4s
- Upstream repo/commit: https://github.com/disneystreaming/smithy4s @ `fb8f0872ed39c72bbb632c4be1275e8f7ed15c2c`
- Version: series/0.19 docs build (SMITHY4S_VERSION=0.19.0)
- Upstream architecture: sbt/mdoc + Docusaurus documentation
- Complete upstream pipeline: sbt/mdoc (example compilation/validation) -> Markdown/MDX conversion -> Nift templates (faithful Docusaurus-inspired, or agent HTML) -> Nift publication
- Licences: TOST-1.0 upstream; experiment tooling Apache-2.0
- Verification: see `../verification/` and `../benchmarks/results.json`.
- Baseline was frozen as source revision + lockfiles/tool versions + measured build commands; generated upstream output is kept on the benchmark host only and summarised in `README.md` and evidence files.
