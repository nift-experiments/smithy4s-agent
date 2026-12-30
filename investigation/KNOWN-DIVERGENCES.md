# Known divergences

See project README for project-specific divergences. General campaign divergences:
- Generated upstream build outputs, dependency trees and raw benchmark artifacts are not committed; reproducible scripts and summary evidence are committed.
- Claude/agent-generated routes may add accessibility skip links or a lightweight search modal compared with upstream.
- External CDN assets (MathJax/Mermaid where used by upstream) retain their upstream external dependency; local assets are copied where required.
- DNS/domain deployment, analytics and unrelated upstream services are not reproduced.
