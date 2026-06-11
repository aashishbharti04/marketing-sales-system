# Architecture

This document explains how the **Marketing &amp; Sales System** is structured and
why. The guiding principle is a **clean, layered architecture**: business rules
live in one place and are reused by every interface (CLI and web).

## High-level overview

```
            ┌──────────────┐        ┌──────────────────────┐
            │     CLI       │        │   Web Dashboard      │
            │  (cli.py)     │        │  (Flask + vanilla JS)│
            └──────┬───────┘        └──────────┬───────────┘
                   │                            │
                   │   both call the same       │  JSON over /api
                   ▼          layer ▼           ▼
            ┌─────────────────────────────────────────────┐
            │            Service layer (services.py)        │
            │   register_customer, place_order, stats, ...  │
            └───────────────┬───────────────────────────────┘
                            │ validates via validation.py
                            ▼
            ┌─────────────────────────────────────────────┐
            │     Data layer (models.py + database.py)      │
            │            SQLAlchemy ORM + sessions          │
            └───────────────┬───────────────────────────────┘
                            ▼
                   ┌──────────────────┐
                   │  SQLite / MySQL   │
                   └──────────────────┘
```

## Layers

### 1. Presentation

- **CLI** (`marketing_sales_system/cli.py`): a menu-driven loop that maps each
  numeric choice to a small action function via a dispatch table. It performs no
  business logic of its own — it only collects input and prints results.
- **Web** (`marketing_sales_system/web/`):
  - `routes.py` renders thin HTML shells (login, dashboard).
  - `api.py` exposes JSON `GET`/`POST` endpoints.
  - `static/js/dashboard.js` is a small vanilla-JS client that fetches from the
    API and renders tables, stat cards, modals and states.

Keeping the front-end thin and the API explicit makes the system easy to test
and to integrate with other clients.

### 2. Service layer (`services.py`)

The **single source of truth** for behaviour. Every create/list operation is a
function here. This is what removed the heavy duplication of the original code,
where each of the ten menu branches re-implemented connect → insert → commit.

Each function:
1. validates its inputs (via `validation.py`),
2. opens a transactional `session_scope()`,
3. performs the operation, and
4. returns plain dictionaries (never leaking ORM objects to callers).

### 3. Validation (`validation.py`)

A small set of composable validators (`required_text`, `positive_int`,
`phone_number`, `parse_date`, …) that raise a single `ValidationError` type. The
web layer maps this to HTTP **422**; the CLI prints a friendly message.

### 4. Data layer (`models.py`, `database.py`)

- `models.py` defines the ORM models for the five domain entities plus `User`.
- `database.py` builds the engine from `DATABASE_URL`, exposes a
  `session_scope()` context manager, and seeds the default admin on first run.

Using the ORM gives us **parameterised queries everywhere** (no SQL injection)
and a single codebase that targets both **SQLite** and **MySQL**.

### 5. Configuration (`config.py`)

An immutable `Config` dataclass sourced entirely from environment variables, with
a `validate()` method that fails fast on insecure production settings.

## Cross-cutting concerns

| Concern | Where it's handled |
| --- | --- |
| **Security headers** | `web/__init__.py` `after_request` |
| **Auth / sessions** | `web/auth.py` (`login_required`, `csrf_protect`) |
| **CSRF** | per-session token issued in `auth.py`, checked on POST |
| **Errors** | `ValidationError` → 422; generic guard in CLI loop |
| **Theming** | CSS custom properties + `data-theme` attribute |

## Request lifecycle (web create)

1. User submits the modal form → `dashboard.js` `POST /api/<resource>` with the
   `X-CSRF-Token` header.
2. `api.py` checks auth + CSRF, then calls the matching `services.*` function.
3. The service validates input and writes via `session_scope()`.
4. A JSON representation (201) returns; the client refreshes the table and stats.

## Why these choices

- **Flask + vanilla JS**: matches the Python codebase, no build toolchain, easy
  to run and deploy, while still delivering a modern UX.
- **SQLAlchemy**: portable across databases and inherently safe against
  injection.
- **SQLite default**: zero-config so anyone can run, test and screenshot the app
  immediately; MySQL remains a one-line switch.
