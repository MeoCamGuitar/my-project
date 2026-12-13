# Repository Guidelines

## Project Structure

`desktop/` contains the Tkinter entry point (`__main__.py`), application shell, API client, and screens in `views/`. `server/` contains Django configuration in `config/` and the `accounts`, `menu`, `sales`, and `reports` apps. Use Django REST Framework (DRF) for the desktop JSON API under `/api/v1/`. Django owns database access, authorization, and business rules. Put Windows build files in `packaging/` and setup and demo material in `docs/`. See the [architecture](docs/architecture.md) and [milestone plan](docs/milestones.md).

## Build, Run, and Test

Run commands from the repository root with the project virtual environment active. SQLite is the current development database; MySQL is deferred until the SQLite flow is complete.

- `python server/manage.py check` validates Django settings.
- `python server/manage.py migrate` applies SQLite migrations.
- `python server/manage.py seed_demo` creates the demo roles, accounts, categories, and menu items idempotently.
- `python server/manage.py test` runs tests through `config.test_runner.ServerTestRunner`, which discovers tests in the local apps from the repository root.
- `python -m desktop` starts the Tkinter application. Set `CAFE_API_URL` to point it at a non-default API address.
- `python -B -m desktop` verifies Tkinter imports without starting the GUI.

The Compose file and installer definitions are still scaffolds. When implementation or verification changes the project status, update `docs/milestones.md` and keep runnable steps in `docs/setup.md` current. Mark a milestone complete only when its acceptance criteria have been verified.

## Coding and Configuration

Follow PEP 8. Use four spaces, `snake_case` for modules and functions, and `PascalCase` for classes. Use `import tkinter as tk`. Validate API input in DRF serializers. Keep sales and reporting rules in Django services shared by API and web views. Enforce permissions and filter records on the server. Put local settings in `.env` and document variable names in `.env.example` using sample values. Never commit `.env`, the SQLite database, or the virtual environment.

## Testing

Place files named `test_*.py` in each Django app's `tests/` package. Cover server-side permissions, repeated payment confirmation, historical prices, shift reconciliation, and agreement between on-screen and exported totals. For desktop changes, manually exercise the affected workflow. Verify the Windows installer on a clean machine or VM.

## Commits and Pull Requests

The project is tracked with Git on branch `main` and remote `origin`. Use short imperative subjects such as `Add shift reconciliation`. Keep commits focused on one task. In pull requests, summarize the change, reference the milestone or issue, report checks run, and attach screenshots for visible UI changes. Update the README and milestone documents whenever features or verification status change.
