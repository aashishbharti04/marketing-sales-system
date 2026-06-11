# Security Policy

## Supported Versions

| Version | Supported |
| ------- | --------- |
| 1.0.x   | ✅        |

## Reporting a Vulnerability

We take security seriously. If you discover a vulnerability, **please do not open
a public issue.** Instead, email the maintainer directly:

📧 **aashish@marketdoctorsonline.com**

Please include:

- A description of the vulnerability and its impact
- Steps to reproduce (a proof of concept if possible)
- Any suggested remediation

You can expect an acknowledgement within **72 hours** and a more detailed
response as we investigate. We'll keep you informed of progress toward a fix and
coordinate disclosure timing with you.

## Security Measures in This Project

This project applies the following safeguards:

- **Parameterised queries** via SQLAlchemy — no string-built SQL (prevents SQL
  injection).
- **Password hashing** with Werkzeug (`pbkdf2`/`scrypt`) — no plaintext secrets.
- **CSRF protection** — state-changing API requests require a per-session token.
- **Input validation** on every field that enters the system.
- **Security headers** — `Content-Security-Policy`, `X-Frame-Options`,
  `X-Content-Type-Options`, `Referrer-Policy`.
- **Secure session cookies** — `HttpOnly`, `SameSite=Lax`, and `Secure` in
  production.
- **Secrets via environment variables** — never committed to source control.
- **Request size limits** to mitigate denial-of-service via large payloads.
- **Output escaping** in the front-end to mitigate XSS.

## Hardening Checklist for Operators

- [ ] Set a strong, unique `SECRET_KEY`
- [ ] Change the default `ADMIN_PASSWORD`
- [ ] Run with `APP_ENV=production` (enables secure cookies, disables debug)
- [ ] Serve over HTTPS behind a trusted reverse proxy
- [ ] Use a managed database with least-privilege credentials
- [ ] Keep dependencies up to date (`pip list --outdated`)
