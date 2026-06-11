<div align="center">

<img src="marketing_sales_system/web/static/img/favicon.svg" alt="Marketing & Sales System logo" width="88" height="88" />

# Marketing &amp; Sales System

**A modern, secure marketing &amp; sales management system — with a command-line interface _and_ a premium web dashboard.**

[![CI](https://github.com/aashishbharti04/marketing-sales-system/actions/workflows/ci.yml/badge.svg)](https://github.com/aashishbharti04/marketing-sales-system/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Code style: ruff](https://img.shields.io/badge/lint-ruff-261230.svg)](https://github.com/astral-sh/ruff)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

</div>

---

## 📖 Project Overview

The **Marketing &amp; Sales System** helps a small business manage its day-to-day
sales operations: registering customers, tracking product inventory, placing and
detailing orders, and handling cancellations.

It began life as a single-file Python script and has been refactored into a
clean, layered, production-ready application that you can run two ways:

- 🖥️ **CLI** — the classic menu-driven workflow, now secure and validated.
- 🌐 **Web Dashboard** — a responsive, accessible Flask app with light/dark mode,
  loading skeletons, empty/error states and a JSON REST API.

Both interfaces share the **same validated service layer**, so behaviour is
identical no matter how you use it. Data is stored in **SQLite by default** (zero
configuration) and can switch to **MySQL** with a single environment variable.

> 💡 The original, unmodified source is preserved untouched in [`legacy/`](legacy/)
> for reference and learning.

---

## ✨ Features

| Area | What you get |
| --- | --- |
| **Customers** | Register customers and the products they're interested in |
| **Products** | Track sellers, brands, types and live inventory (stock capped per product) |
| **Orders** | Place orders with quantities, attach delivery details |
| **Cancellations** | Record cancellation requests with reasons &amp; confirmation |
| **Dashboard** | Live summary cards (customers, products, orders, total stock, cancellations) |
| **Auth** | Session login with hashed passwords (no more hard-coded credentials) |
| **Theming** | First-class **dark &amp; light mode** with system-preference detection |
| **Responsive** | Tuned layouts for mobile, tablet and desktop |
| **Accessible** | Semantic HTML, skip link, focus states, `prefers-reduced-motion` |
| **Secure** | Parameterised queries, CSRF tokens, input validation, security headers |
| **REST API** | Clean JSON endpoints under `/api` — easy to integrate |
| **Tested** | Full pytest suite covering services, validation and the web layer |

---

## 📸 Screenshots

| Dashboard (Light) | Dashboard (Dark) |
| --- | --- |
| ![Dashboard overview, light theme](docs/screenshots/dashboard-overview.png) | ![Dashboard overview, dark theme](docs/screenshots/dashboard-dark.png) |

| Data Table | Add Form (Modal) |
| --- | --- |
| ![Products table](docs/screenshots/products.png) | ![Add product modal form](docs/screenshots/add-form.png) |

| Login | Mobile |
| --- | --- |
| ![Login screen](docs/screenshots/login.png) | <img src="docs/screenshots/mobile-overview.png" alt="Mobile dashboard" width="260" /> |

> Regenerate screenshots anytime with `python scripts/capture_screenshots.py`.

---

## 🚀 Installation Guide

### Prerequisites

- **Python 3.10+**
- (Optional) **MySQL 8+** if you want to use MySQL instead of the default SQLite

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/aashishbharti04/marketing-sales-system.git
cd marketing-sales-system

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your environment file
cp .env.example .env        # Windows: copy .env.example .env
```

That's it — no database setup required. The app creates a local SQLite database
and a default `admin` user on first run.

---

## 🧭 Usage Guide

### Run the Web Dashboard

```bash
python app.py
```

Open <http://127.0.0.1:5000> and sign in with the default demo account:

| Username | Password |
| --- | --- |
| `admin` | `admin123` |

> ⚠️ **Change these in production** via the `ADMIN_USERNAME` / `ADMIN_PASSWORD`
> environment variables.

Want sample data to explore? Seed it:

```bash
python scripts/seed_demo_data.py
```

### Run the CLI

```bash
python main.py
# or
python -m marketing_sales_system
```

You'll get the familiar menu — register customers/products/orders, add delivery
details, cancel orders, and display every table.

---

## ⚙️ Configuration Guide

All configuration is via environment variables (see [`.env.example`](.env.example)):

| Variable | Default | Description |
| --- | --- | --- |
| `APP_ENV` | `development` | `development` or `production` |
| `DEBUG` | auto | Flask debug mode (off in production) |
| `SECRET_KEY` | dev placeholder | **Required in production.** Signs sessions |
| `DATABASE_URL` | SQLite file | e.g. `mysql+pymysql://root:pwd@localhost/db` |
| `ADMIN_USERNAME` | `admin` | Seeded admin login |
| `ADMIN_PASSWORD` | `admin123` | Seeded admin password (**change it!**) |
| `HOST` | `127.0.0.1` | Web server bind address |
| `PORT` | `5000` | Web server port |
| `MAX_STOCK_PER_PRODUCT` | `3000` | Inventory cap (from the original system) |

### Using MySQL

```bash
pip install PyMySQL
# in .env:
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/marketing_system
```

Generate a strong secret key:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

---

## ☁️ Deployment Guide

For production, run behind a WSGI server such as **Gunicorn** (Linux/macOS) or
**Waitress** (Windows):

```bash
# Gunicorn
pip install gunicorn
gunicorn "app:app" --bind 0.0.0.0:8000 --workers 3

# Waitress (Windows-friendly)
pip install waitress
waitress-serve --port=8000 app:app
```

A minimal production checklist:

- [ ] Set `APP_ENV=production`
- [ ] Set a strong `SECRET_KEY`
- [ ] Change `ADMIN_PASSWORD`
- [ ] Point `DATABASE_URL` at a managed database
- [ ] Terminate TLS at a reverse proxy (nginx/Caddy) — enables secure cookies

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for Docker and platform notes.

---

## 🤝 Contributing Guide

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md).

```bash
pip install -r requirements-dev.txt
ruff check .       # lint
pytest             # run tests
```

---

## ❓ FAQ

<details>
<summary><strong>Do I need MySQL to run this?</strong></summary>

No. SQLite is the default and requires zero setup. MySQL is fully supported via
`DATABASE_URL` if you prefer it.
</details>

<details>
<summary><strong>Where did the original code go?</strong></summary>

It's preserved verbatim in [`legacy/`](legacy/). The new app reproduces all of
its functionality — just securely and with a UI.
</details>

<details>
<summary><strong>Is it secure?</strong></summary>

The rewrite fixes the original SQL injection and hard-coded-credential issues,
adds input validation, CSRF protection, hashed passwords and security headers.
See [SECURITY.md](SECURITY.md).
</details>

<details>
<summary><strong>Can I use the API on its own?</strong></summary>

Yes — every resource has JSON `GET`/`POST` endpoints under `/api`. See
[docs/API.md](docs/API.md).
</details>

---

## 📚 Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Folder Structure](docs/FOLDER_STRUCTURE.md)
- [API Reference](docs/API.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Development Setup](docs/DEVELOPMENT.md)

---

## 📄 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE).

---

<div align="center">

### 📬 Contact &amp; Connect

**Email:** [aashish@marketdoctorsonline.com](mailto:aashish@marketdoctorsonline.com)

[LinkedIn](https://in.linkedin.com/in/aashana1012) ·
[GitHub](https://github.com/aashishbharti04) ·
[YouTube](https://www.youtube.com/@CodeWithAsur) ·
[Instagram](https://www.instagram.com/asurwave1012?igsh=ZDBlY2NtczJ5cmMw)

<sub>© 2026 Marketing &amp; Sales System. All rights reserved.</sub>

<sub>This project is open source and available for educational, learning, and community contributions.</sub>

</div>
