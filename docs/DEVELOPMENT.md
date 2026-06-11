# Development Setup Guide

A step-by-step guide to getting a productive local environment.

## Prerequisites

- **Python 3.10+**
- **git**
- (Optional) **MySQL** if you want to develop against it instead of SQLite

## 1. Clone &amp; create a virtual environment

```bash
git clone https://github.com/aashishbharti04/marketing-sales-system.git
cd marketing-sales-system

python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\Activate.ps1
```

## 2. Install dependencies

```bash
pip install -r requirements-dev.txt   # runtime + test + lint tools
cp .env.example .env                   # Windows: copy .env.example .env
```

## 3. Run the app

```bash
# Web dashboard (auto-reloads in debug)
python app.py

# CLI
python main.py
```

Default login: `admin` / `admin123`.

## 4. Seed sample data

```bash
python scripts/seed_demo_data.py
```

## 5. Run the quality gates

```bash
ruff check .          # lint
ruff format .         # auto-format
pytest                # run tests
pytest --cov=marketing_sales_system --cov-report=term-missing   # with coverage
```

All of these run in CI on every push and pull request.

## 6. Regenerate screenshots (optional)

The README images are generated with Playwright:

```bash
pip install playwright
python -m playwright install chromium
python scripts/capture_screenshots.py
```

Outputs land in `docs/screenshots/`.

## Project conventions

- **Business logic goes in `services.py`** — keep the CLI and web layers thin.
- **Validate inputs** in `validation.py` and reuse the validators.
- **Every new behaviour gets a test** in `tests/`.
- **Return dicts, not ORM objects**, from services.
- Run `ruff format .` before committing.

## Common tasks

### Add a new field to a model

1. Edit the model in `models.py`.
2. Update the corresponding `to_dict()`.
3. Update the relevant `services.py` function and its validation.
4. Update the API field list in `web/static/js/dashboard.js` (columns/fields).
5. Add/adjust tests.

> This project uses `Base.metadata.create_all()` for schema creation. For a real
> production database with existing data, introduce a migration tool such as
> Alembic before changing live schemas.

### Switch to MySQL locally

```bash
pip install PyMySQL
# in .env:
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/marketing_system
```

Create the database once (`CREATE DATABASE marketing_system;`); tables are
created automatically on first run.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `RuntimeError: SECRET_KEY must be set…` | You set `APP_ENV=production` — set a real `SECRET_KEY`, or use `development`. |
| Web login fails | Delete `instance/marketing_sales.db` to re-seed the admin, or check `ADMIN_*` env vars. |
| `ModuleNotFoundError` | Activate the virtual environment and reinstall requirements. |
| MySQL connection errors | Ensure the server is running and `DATABASE_URL` is correct; install `PyMySQL`. |
