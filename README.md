# Smithy4s — agent-optimised Nift migration

**Operation Imagineering · unofficial Nift Labs experiment · Nift v4.24.0**  
Not affiliated with, authorised by, sponsored by or endorsed by Smithy4s or any related company or foundation.

## Pinned inputs and licences

- Upstream: https://github.com/disneystreaming/smithy4s @ `fb8f0872ed39c72bbb632c4be1275e8f7ed15c2c` (series/0.19 docs build (SMITHY4S_VERSION=0.19.0))
- Stack: sbt/mdoc + Docusaurus documentation
- Licences: TOST-1.0 upstream; experiment tooling Apache-2.0
- See `ATTRIBUTION.md`, `upstream-provenance.json` and `LICENSE` (experiment tooling Apache-2.0).


## Architecture (agent-optimised · agent-primary maintenance)

The same validated mdoc output and conversion are published through a single lightweight Nift docs template, a dependency-free sidebar/search/tab/copy/theme script and compact CSS. No Docusaurus runtime or theme asset tree is shipped; the preserved base path `/smithy4s/` and all trailing-slash routes match upstream.

Nift remains a build/publication and dependency layer; upstream compilers/parsers/generators listed above continue to own their domains. No Nift core modifications were made.

## Verified results

- Site verification: **0 issues**; route parity 69 expected / 69 produced; content mismatches 0; link audit 574 links / 0 anchors / 0 issues.
- Site negative controls: detected 5/5 (broken_internal_link, broken_anchor, missing_page, missing_code_example, missing_search_entry); clean-after-restore: True.

Full structured reports: `verification/verify-site.json`, `verification/verify-api.json`, `verification/negative-site.json`; raw benchmark samples: `benchmarks/results.json`.

## Measured performance (single Linode g6-dedicated-4, 4 dedicated vCPU / 8 GiB, us-sea, Ubuntu 24.04)

- Upstream complete cold: sbt/mdoc **307.12 s** (peak 2282 MiB) + Docusaurus build **12.469 s (n=2; range 11.060–13.878)** ≈ **319.59 s**; warm no-change: mdoc **89.02 s** + Docusaurus **11.124 s (n=2; range 11.084–11.164)** ≈ **100.14 s**.
- This variant (agent): complete cold **312.42 s**; complete warm **94.30 s**. Without re-running sbt/mdoc: cold prepare+Nift **5.297 s (n=5; range 5.250–5.315)**, warm **5.280 s (n=5; range 5.194–5.455)**, template edit **0.051 s (n=5; range 0.050–0.054)**, guide edit (prepared Markdown → Nift) **5.189 s (n=3; range 5.144–5.235)**, navigation edit **5.474 s (n=2; range 5.422–5.526)**, targeted page **6.9 ms**, search index **1.094 s (n=5; range 1.069–1.133)**.
- Upstream output 69 HTML pages, 171 files, 7.5 MB, JS 1.4 MB, CSS 83.1 KB, initial-route JS 470.8 KB. This variant output 69 HTML pages, 83 files, 1.7 MB, JS 6.0 KB, CSS 9.2 KB, initial JS 6.0 KB. All 69 routes, 324 code blocks (whitespace/JVM-identity-normalised), headings, tabs and mdoc examples verified (0 mismatches).

Medians with sample counts/range are in `benchmarks/results.json`; expensive upstream pipelines are qualified observations as noted. Benchmark scripts are in `verification/` (copied from campaign scripts) and `scripts/`.

## Reproduce

```sh
# 1. Obtain the pinned upstream source and lockfiles (see investigation/EXTERNAL-INPUTS.md)
# 2. Generate the required upstream stage (Sphinx / Doxygen XML / sbt mdoc / Eleventy source / Next build reference)
# 3. Prepare Nift contexts (paths depend on local checkout)
python3 scripts/prepare.py --help   # project-specific options; see investigation/BASELINE.md
# 4. Publish and verify
nift build --all
python3 verification/verify_sites.py --help
```

The published repository intentionally omits generated pages, dependency trees, lock caches and (for Disney) upstream copyrighted content. Upstream build outputs and source checkouts for OpenUSD/Newton are large and acquired from the pinned revisions; Doxygen extraction is performed by `scripts/doxygen_extract.py` where applicable. Full commands and tool versions are recorded in `investigation/BASELINE.md` and the campaign evidence.

## Known divergences and limitations

- mdoc/JVM output is not byte-deterministic: anonymous class identity hashes (`@hex`) and lambda IDs vary between runs; verification normalises these and treats output as semantic deterministic.
- Docusaurus footnote headings and home page H1 placement differ structurally in the Nift templates; text, links and code content match. Missing Tabs syntax/navigation labels are preserved.
- Upstream Docusaurus site builds include an MDX syntax-highlight comment convention (`// highlight-start` / `end`); marker lines are stripped from rendered code to match upstream.
- The Agent variant routes home/404 through the docs shell rather than Docusaurus's standalone landing components, preserving content and links with a simpler layout.

## Maintenance and reproduction notes

- Main migration workbook: `MIGRATION.md`; operational handover: `HANDOVER.md`; agent instructions: `AGENTS.md`.
- Incremental behaviour uses Nift tracked-page/dependency state; generated contexts, outputs, subject caches and large acquired inputs are not committed.
- See `investigation/` for baseline, external inputs, parity contract, known divergences and status.

## Licence

Experiment tooling, templates and newly authored scripts: Apache-2.0. Upstream content remains under its upstream licence/notice; see `ATTRIBUTION.md`.
