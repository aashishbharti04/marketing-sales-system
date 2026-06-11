# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-06-11

The first stable, production-ready release — a complete refactor of the original
two-file script into a layered, secure, documented open-source project.

### Added
- 🌐 **Web dashboard** (Flask + vanilla JS): responsive layout, dark/light mode,
  loading skeletons, empty/error states, toasts and modal forms.
- 🔌 **JSON REST API** under `/api` for every resource.
- 🗄️ **SQLAlchemy data layer** supporting **SQLite (default)** and **MySQL**.
- 🔐 **Authentication** with hashed passwords and a seeded admin account.
- 🛡️ **Security**: CSRF protection, input validation, security headers
  (CSP, X-Frame-Options, etc.) and secure session cookies.
- 🧱 **Service layer** shared by the CLI and the web app (removes duplication).
- 🧪 **Test suite** (pytest) covering services, validation and the web layer.
- 📚 **Documentation**: architecture, folder structure, API, deployment and
  development guides.
- 🤖 **CI** with GitHub Actions (lint + test on multiple Python versions).
- 🧰 Open-source scaffolding: README, LICENSE (MIT), CONTRIBUTING,
  CODE_OF_CONDUCT, SECURITY, issue/PR templates, `.env.example`.
- 📸 Automated screenshot capture script (Playwright).

### Changed
- ♻️ Rewrote the CLI with a dispatch table, input validation and error handling.
- 🏷️ Renamed and corrected the database schema (`varachar` typo fixed,
  `mobile_number` stored as text, `date_to_deliver` stored as a real date).
- 📦 Configuration moved entirely to environment variables.

### Fixed
- 🐞 **Listings only ever showed one record** — every display loop in the
  original `break`-ed after the first row. Now all rows are returned.
- 🔓 **SQL injection** — all queries are now parameterised via the ORM.
- 🔑 **Hard-coded credentials** — database password and login are no longer in
  source code.
- 🔌 The database connection is now always closed via a session context manager.

### Preserved
- 🗃️ The original, unmodified scripts are kept in [`legacy/`](legacy/).
