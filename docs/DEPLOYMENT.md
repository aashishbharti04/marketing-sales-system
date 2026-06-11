# Deployment Guide

This guide covers running the **Marketing &amp; Sales System** web dashboard in
production. The CLI requires no deployment — it runs locally.

## 1. Production configuration

Set these environment variables (e.g. in your platform's secrets manager):

```bash
APP_ENV=production
DEBUG=false
SECRET_KEY=<a long random value>     # python -c "import secrets; print(secrets.token_urlsafe(48))"
ADMIN_USERNAME=<your admin user>
ADMIN_PASSWORD=<a strong password>
DATABASE_URL=mysql+pymysql://user:pass@host:3306/marketing_system   # or leave unset for SQLite
PORT=8000
```

> In `production`, the app **refuses to start** with the default `SECRET_KEY` or
> default `ADMIN_PASSWORD` — a deliberate safety check.

## 2. WSGI server

The Flask dev server is **not** for production. Use a real WSGI server.

### Gunicorn (Linux / macOS)

```bash
pip install -r requirements.txt gunicorn
gunicorn "app:app" --bind 0.0.0.0:8000 --workers 3 --timeout 60
```

### Waitress (Windows)

```bash
pip install -r requirements.txt waitress
waitress-serve --port=8000 app:app
```

## 3. Reverse proxy + HTTPS

Run the app behind nginx or Caddy to terminate TLS. Example nginx snippet:

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate     /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    location / {
        proxy_pass         http://127.0.0.1:8000;
        proxy_set_header   Host $host;
        proxy_set_header   X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header   X-Forwarded-Proto $scheme;
    }
}
```

HTTPS is required for the app's `Secure` session cookies to be sent.

## 4. Docker

A minimal `Dockerfile`:

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn
COPY . .

ENV APP_ENV=production PORT=8000
EXPOSE 8000
CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:8000", "--workers", "3"]
```

Build &amp; run:

```bash
docker build -t marketing-sales-system .
docker run -p 8000:8000 \
  -e SECRET_KEY=$(python -c "import secrets;print(secrets.token_urlsafe(48))") \
  -e ADMIN_PASSWORD=change-me-please \
  marketing-sales-system
```

## 5. Database notes

- **SQLite** (default) is fine for single-instance, low-write deployments. The
  database file lives under `instance/`. Back it up like any file.
- **MySQL** is recommended for multi-worker / multi-instance setups. Create the
  database first; the app creates its tables automatically on startup.

## 6. Health checks

Point your platform's health check at:

```
GET /healthz   →   200 {"status": "ok"}
```

## 7. Zero-downtime tips

- Run multiple Gunicorn workers behind the proxy.
- Use a managed database with automated backups.
- Roll deploys behind the proxy; `/healthz` gates traffic.
