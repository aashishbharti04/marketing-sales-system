# Legacy (Original) Source

This folder preserves the **original, unmodified** source of the project exactly
as it was before the refactor, for reference and learning.

| File | Original name | Purpose |
| --- | --- | --- |
| `original_source_code.py` | `sorce code.py` | The menu-driven CLI program |
| `original_table_creation.py` | `table creation.py` | MySQL table creation script |

> ⚠️ **Do not run these in production.** They are kept only for historical
> reference. The original code contained SQL injection vulnerabilities,
> hard-coded credentials, and a bug where every "display" option printed only
> the first row. All of these are fixed in the new application at the project
> root — which faithfully reproduces every original feature.

See [CHANGELOG.md](../CHANGELOG.md) for the full list of what changed and why.
