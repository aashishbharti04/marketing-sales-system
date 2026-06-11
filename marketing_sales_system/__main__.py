"""Package entry point.

``python -m marketing_sales_system`` launches the CLI; pass ``web`` to launch the
web dashboard instead.
"""

from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if argv and argv[0] == "web":
        from .config import get_config
        from .web import create_app

        config = get_config()
        app = create_app(config)
        app.run(host=config.host, port=config.port, debug=config.debug)
        return 0

    from .cli import run

    return run()


if __name__ == "__main__":
    raise SystemExit(main())
