# Contributing

Thanks for your interest in improving **odoo_rest_api_starter**.

## Development setup

1. Follow [INSTALL.md](INSTALL.md) to run Odoo 18 with this module.
2. Prefer a dedicated database for development.
3. Enable developer mode when working on views / security.

## Coding guidelines

- Target **Odoo 18** and **Python 3.11+**.
- Follow PEP 8 and existing module style (type hints + docstrings).
- Keep controllers thin — put business logic in `services/`.
- Reuse helpers in `utils/` instead of duplicating validation / response code.
- All API responses must use the unified JSON envelope.

## Pull requests

1. Fork the repository and create a feature branch.
2. Add or update tests under `tests/` when behavior changes.
3. Update `API.md` / `CHANGELOG.md` when endpoints or contracts change.
4. Open a PR with a clear description of the problem and solution.

## Reporting issues

Please include:

- Odoo version and edition (Community / Enterprise)
- Python version
- Steps to reproduce
- Expected vs actual response (JSON body + HTTP status)
