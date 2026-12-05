"""Package entrypoint to allow running `python -m script_calendar`.

This module delegates to the CLI implementation under `cli.__main__` so the
package can be executed as a module during development and in production.
"""
from __future__ import annotations

from script_calendar.cli.__main__ import main


if __name__ == "__main__":
    raise SystemExit(main())
