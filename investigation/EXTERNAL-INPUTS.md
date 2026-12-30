# External inputs

- Upstream repository `https://github.com/disneystreaming/smithy4s` at `fb8f0872ed39c72bbb632c4be1275e8f7ed15c2c` (series/0.19 docs build (SMITHY4S_VERSION=0.19.0)).
- External toolchains: sbt/mdoc (example compilation/validation) -> Markdown/MDX conversion -> Nift templates (faithful Docusaurus-inspired, or agent HTML) -> Nift publication.
- Any notebooks, GitHub API catalogue data, Doxygen XML, Sphinx HTML, mdoc output or assets are generated from pinned upstream inputs; generated outputs are not committed. See `BASELINE.md` and `README.md` for acquisition/build commands.
