# Folder Structure

```
marketing-sales-system/
├── app.py                          # WSGI entry point for the web dashboard
├── main.py                         # Convenience launcher for the CLI
├── pyproject.toml                  # Packaging, tooling (ruff, pytest) config
├── requirements.txt                # Runtime dependencies
├── requirements-dev.txt            # Dev/CI dependencies
├── .env.example                    # Sample environment configuration
├── .gitignore
│
├── marketing_sales_system/         # ── Application package ──
│   ├── __init__.py                 # Package metadata (version, author)
│   ├── __main__.py                 # `python -m marketing_sales_system` entry
│   ├── config.py                   # Env-based configuration (immutable dataclass)
│   ├── database.py                 # Engine + session_scope() + init_db()/seed
│   ├── models.py                   # SQLAlchemy ORM models (5 entities + User)
│   ├── validation.py               # Input validators + ValidationError
│   ├── services.py                 # Business logic (shared by CLI & web)
│   ├── cli.py                      # Menu-driven command-line interface
│   │
│   └── web/                        # ── Flask web dashboard ──
│       ├── __init__.py             # App factory + security headers
│       ├── routes.py               # HTML page routes (login, dashboard)
│       ├── api.py                  # JSON REST API blueprint (/api)
│       ├── auth.py                 # Session auth, login_required, CSRF
│       ├── templates/
│       │   ├── base.html           # Shared HTML shell (SEO, theme bootstrap)
│       │   ├── login.html
│       │   ├── dashboard.html
│       │   └── partials/
│       │       └── footer.html     # Professional footer (contact, social)
│       └── static/
│           ├── css/styles.css      # Design system (light/dark, responsive)
│           ├── js/theme.js         # Theme toggle + footer year
│           ├── js/dashboard.js     # SPA logic, API client, states
│           └── img/favicon.svg
│
├── tests/                          # ── Test suite (pytest) ──
│   ├── conftest.py                 # Fixtures: isolated DB, test client
│   ├── test_services.py            # Unit tests for the service layer
│   └── test_web.py                 # Integration tests for routes + API
│
├── scripts/                        # ── Developer utilities ──
│   ├── seed_demo_data.py           # Populate sample data
│   └── capture_screenshots.py      # Playwright screenshot generator
│
├── docs/                           # ── Documentation ──
│   ├── ARCHITECTURE.md
│   ├── FOLDER_STRUCTURE.md         # (this file)
│   ├── API.md
│   ├── DEPLOYMENT.md
│   ├── DEVELOPMENT.md
│   └── screenshots/                # Generated PNGs used in the README
│
├── legacy/                         # ── Original code, preserved verbatim ──
│   ├── original_source_code.py
│   └── original_table_creation.py
│
└── .github/                        # ── GitHub configuration ──
    ├── workflows/ci.yml            # Lint, test, build, deploy-readiness
    ├── PULL_REQUEST_TEMPLATE.md
    └── ISSUE_TEMPLATE/
        ├── bug_report.md
        ├── feature_request.md
        └── config.yml
```

## Naming conventions

- **Packages / modules**: `snake_case` (e.g. `marketing_sales_system`).
- **Classes**: `PascalCase` (e.g. `Customer`, `OrderDetail`).
- **Functions / variables**: `snake_case`.
- **Constants**: `UPPER_SNAKE_CASE`.
- **Templates / static**: lowercase, hyphen-free filenames.

## Where to add things

| You want to… | Edit / add |
| --- | --- |
| Add a business rule | `services.py` (+ a test) |
| Add a validation rule | `validation.py` |
| Add a DB field/table | `models.py` |
| Add an API endpoint | `web/api.py` |
| Add a page | `web/routes.py` + a template |
| Change styling | `web/static/css/styles.css` |
| Change dashboard behaviour | `web/static/js/dashboard.js` |
