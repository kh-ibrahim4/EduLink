# Contributing

## Setup

Follow [Getting started](README.md#getting-started), then install the development tools:

```bash
pip install -r requirements-dev.txt
pre-commit install
```

## Workflow

1. Create a branch from `main`, such as `feature/notifications` or `fix/booking-time`.
2. Make small commits with a message that says what changed, in the imperative: `Add price filter to course list`.
3. Run the checks below.
4. Open a pull request and fill in the template.

## Checks

| Check | Command |
|---|---|
| Tests | `python manage.py test` |
| Coverage | `coverage run manage.py test` then `coverage report` |
| Python lint | `ruff check .` |
| Python format | `ruff format .` |
| Templates | `djlint templates --lint` |

The same checks run on GitHub Actions for every push and pull request.

## Conventions

- Pages use function-based views and named URLs.
- Business rules live in models or forms, so the website and the API share them.
- Every new rule gets a test.
