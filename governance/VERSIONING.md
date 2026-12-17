# G1S Versioning

| Artifact | Scheme |
|----------|--------|
| Python package | SemVer in `pyproject.toml` |
| STANDARD.md | Candidate stage + draft (e.g. 0.1) |
| Eval suite | `suite_version` in eval reports |
| Evidence bundle | `standard_version` + `bundle_hash` |

Breaking normative MUST changes require a clear changelog entry and, for 1.0+, a major version bump of the package when behavior for deployers changes incompatibly.
