"""WSGI entry point for the web dashboard.

Run locally with ``python app.py`` or in production with a WSGI server, e.g.
``gunicorn "app:app"``.
"""

from __future__ import annotations

from marketing_sales_system.config import get_config
from marketing_sales_system.web import create_app

config = get_config()
app = create_app(config)


if __name__ == "__main__":
    app.run(host=config.host, port=config.port, debug=config.debug)
