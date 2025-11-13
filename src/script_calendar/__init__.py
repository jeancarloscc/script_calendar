"""script_calendar package: public surface.

This package follows a minimal Clean Architecture layout:
- core: entities and use-cases
- ports: interfaces
- adapters: concrete implementations
- cli: small entrypoint for manual runs

Keep this file small — it re-exports the package version and a tiny helper.
"""

__all__ = ["__version__"]

__version__ = "0.1.0"
