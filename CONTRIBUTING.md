# Contributing to Marketing &amp; Sales System

First off — thank you for taking the time to contribute! 🎉
This project is open source and welcomes contributions of all kinds: bug
reports, feature ideas, documentation improvements and code.

## Code of Conduct

By participating, you agree to uphold our [Code of Conduct](CODE_OF_CONDUCT.md).
Please be respectful and constructive.

## Ways to Contribute

- 🐛 **Report bugs** using the [Bug Report template](.github/ISSUE_TEMPLATE/bug_report.md)
- 💡 **Request features** using the [Feature Request template](.github/ISSUE_TEMPLATE/feature_request.md)
- 📖 **Improve docs** — typos, clarifications and examples are all welcome
- 🧑‍💻 **Submit code** via a Pull Request

## Development Setup

```bash
git clone https://github.com/aashishbharti04/marketing-sales-system.git
cd marketing-sales-system

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1

pip install -r requirements-dev.txt
cp .env.example .env
```

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for a deeper walkthrough.

## Before You Open a Pull Request

Please make sure the following pass locally:

```bash
ruff check .       # linting
ruff format .      # auto-formatting (optional but appreciated)
pytest             # all tests green
```

### Pull Request Guidelines

1. **Fork** the repo and create a branch from `main`:
   `git checkout -b feature/short-description`
2. Keep changes **focused** — one logical change per PR.
3. **Add tests** for any new behaviour.
4. **Update docs** if you change behaviour or configuration.
5. Write a clear PR description (the template will guide you).
6. Ensure CI is green.

## Commit Messages

We loosely follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add CSV export to the customers view
fix: reject negative quantities in place_order
docs: clarify MySQL configuration
test: cover cancellation confirmation flow
```

## Project Architecture

A quick orientation before diving in:

- **`marketing_sales_system/services.py`** — all business logic lives here.
  Both the CLI and the web API call into it. Add new behaviour here first.
- **`marketing_sales_system/validation.py`** — input validation rules.
- **`marketing_sales_system/web/`** — Flask app, routes, API and templates.
- **`tests/`** — pytest suite. New code should come with tests.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full picture.

## Questions?

Open a [discussion or issue](https://github.com/aashishbharti04/marketing-sales-system/issues)
— we're happy to help. Thank you for making this project better! 💜
