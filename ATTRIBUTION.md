# Attribution and licence

This is an unofficial Nift Labs experimental migration created for Operation Imagineering. It is not affiliated with, authorised by, sponsored by or endorsed by Smithy4s or any related company or foundation.

## Upstream project

- Repository: https://github.com/disneystreaming/smithy4s
- Pinned revision: `fb8f0872ed39c72bbb632c4be1275e8f7ed15c2c`
- Documentation/release: series/0.19 docs build (SMITHY4S_VERSION=0.19.0)
- Stack: sbt/mdoc + Docusaurus documentation
- Pipeline: sbt/mdoc (example compilation/validation) -> Markdown/MDX conversion -> Nift templates (faithful Docusaurus-inspired, or agent HTML) -> Nift publication
- Licence summary: TOST-1.0 upstream; experiment tooling Apache-2.0

## Source and content notices

- Source: sbt/mdoc validated Markdown/MDX docs and Docusaurus website @ commit fb8f0872ed39c72bbb632c4be1275e8f7ed15c2c
- Licence: Tomorrow Open Source Technology License 1.0 (TOST-1.0)
- Docusaurus theme/FontAwesome/logo assets retain upstream terms; mdoc output contains nondeterministic JVM identity hashes disclosed in known divergences.

## Experiment material

Original migration preparation scripts, Nift templates, client CSS/JS, verification harnesses and benchmark tooling are licensed under Apache-2.0 (`LICENSE`). Upstream documentation, code comments, images, logos and generated API text remain the work of their respective authors and are reproduced only where upstream licensing permits. Where redistribution rights are unclear, upstream content is excluded from the published repository and reconstructed locally from the pinned source.

The migration variant is **agent-optimised**. Measurements and verification are specific to the pinned revisions and the single test host recorded in the evidence files. No upstream maintainers were contacted.
