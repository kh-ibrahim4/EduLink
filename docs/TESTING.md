# Testing and code quality

## Tests

```bash
python manage.py test
python manage.py test tests.test_business_rules
```

| File | Covers |
|---|---|
| `tests/base.py` | Shared users, course, lessons and slot |
| `tests/test_business_rules.py` | BR-1 to BR-10 |
| `tests/test_pages.py` | Pages, permissions and admin |
| `tests/test_api.py` | REST endpoints and status codes |
| `tests/test_flows.py` | Login, profile, tutor content, demo data, template filter |

Django creates a temporary database for the run, so the database user needs permission to create one.

## Coverage

```bash
coverage run manage.py test
coverage report
```

The build fails below 90%.

## Linters

| Tool | Command | Checks |
|---|---|---|
| Ruff | `ruff check .` | Python errors, imports, common bugs |
| Ruff format | `ruff format .` | Python style |
| djLint | `djlint templates --lint` | Django templates |
| django-upgrade | via pre-commit | Outdated Django syntax |

Install the hooks once with `pre-commit install`; they then run on every commit.
