<div align="center">

<img src="static/img/logo.svg" alt="EduLink logo" width="96">

# EduLink

[![CI](https://github.com/kh-ibrahim4/EduLink/actions/workflows/ci.yml/badge.svg)](https://github.com/kh-ibrahim4/EduLink/actions/workflows/ci.yml)

**Recorded courses and private tutoring sessions in one place.**

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-3.18-A30000)
![MySQL](https://img.shields.io/badge/MySQL-database-4479A1?logo=mysql&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white)
![Ruff](https://img.shields.io/badge/code%20style-ruff-D7FF64?logo=ruff&logoColor=black)

[Features](#features) · [Screenshots](#screenshots) · [Getting started](#getting-started) · [API](#rest-api) · [Documentation](#documentation)

<img src="docs/screenshots/demo.gif" alt="Animated tour of the EduLink home page" width="860">

</div>

## About

A student who studies a recorded course and gets stuck on a lesson can book a private session with the tutor of that
course. EduLink covers both sides: courses with progress tracking, and a booking system with a clear lifecycle.

Final project for *Advanced Web Programming (Django)*, Faculty of Information Technology, The Islamic University.
Supervised by Eng. Alaa Emad Al-Hout, 2026-2027.

## Features

| Role | What they can do |
|---|---|
| **Visitor** | Browse published courses and approved tutors |
| **Student** | Search, filter and enroll in courses, track progress, save favorites, book and cancel sessions, review tutors |
| **Tutor** | Manage own courses, lessons and time slots, accept or reject bookings, mark sessions done, see a dashboard |
| **Admin** | Approve tutors (admin action), manage categories, courses, enrollments and reviews |

**Under the hood:** ten business rules enforced on the server, row locking against double booking, a REST API with
token authentication, a `role_required` decorator, a last-activity middleware, session-based favorites, a custom
`rating_stars` template filter and a responsive layout with light and dark themes and light motion effects that respect the reduced-motion setting.

## Screenshots

| Home | Course catalogue |
|---|---|
| ![Home](docs/screenshots/visitor-home.jpg) | ![Course list](docs/screenshots/visitor-courses.jpg) |
| **Course progress** | **Booking a session** |
| ![Course with progress](docs/screenshots/student-course.jpg) | ![Tutor page](docs/screenshots/student-tutor.jpg) |
| **Tutor dashboard** | **Admin: tutor approval** |
| ![Dashboard](docs/screenshots/tutor-dashboard.jpg) | ![Admin profiles](docs/screenshots/admin-tutors.jpg) |

### Light and dark

| Light | Dark |
|---|---|
| ![Dashboard in light theme](docs/screenshots/tutor-dashboard.jpg) | ![Dashboard in dark theme](docs/screenshots/dark-dashboard.jpg) |

### On a phone

<div align="center">
<img src="docs/screenshots/mobile-home.jpg" alt="Home on a phone" width="240">
<img src="docs/screenshots/mobile-bookings.jpg" alt="Bookings on a phone" width="240">
<img src="docs/screenshots/mobile-dashboard.jpg" alt="Dashboard on a phone" width="240">
</div>

### All pages by role

<details>
<summary><b>Visitor</b></summary>
<br>

| | |
|---|---|
| **Search and filters** | **Course page** |
| ![Search and filters](docs/screenshots/visitor-search.jpg) | ![Course page](docs/screenshots/visitor-course.jpg) |

| **Tutors** | **REST API** |
| ![Tutors](docs/screenshots/visitor-tutors.jpg) | ![REST API](docs/screenshots/api-courses.jpg) |
| **Log in** | **Sign up** |
| ![Log in](docs/screenshots/visitor-login.jpg) | ![Sign up](docs/screenshots/visitor-register.jpg) |

</details>

<details>
<summary><b>Student</b></summary>
<br>

| | |
|---|---|
| **My learning** | **Lesson** |
| ![My learning](docs/screenshots/student-my-courses.jpg) | ![Lesson](docs/screenshots/student-lesson.jpg) |

| **Favorites** | **My bookings** |
| ![Favorites](docs/screenshots/student-favorites.jpg) | ![My bookings](docs/screenshots/student-bookings.jpg) |
| **Review** | **Profile** |
| ![Review](docs/screenshots/student-review.jpg) | ![Profile](docs/screenshots/student-profile.jpg) |

</details>

<details>
<summary><b>Tutor</b></summary>
<br>

| | |
|---|---|
| **My courses** | **Course form** |
| ![My courses](docs/screenshots/tutor-courses.jpg) | ![Course form](docs/screenshots/tutor-course-form.jpg) |

| **Available times** | **Session bookings** |
| ![Available times](docs/screenshots/tutor-slots.jpg) | ![Session bookings](docs/screenshots/tutor-bookings.jpg) |

</details>

<details>
<summary><b>Admin</b></summary>
<br>

| | |
|---|---|
| **Admin panel** | **Courses** |
| ![Admin panel](docs/screenshots/admin-home.jpg) | ![Courses](docs/screenshots/admin-courses.jpg) |

</details>

Every page is explained in the [user guide](docs/USER_GUIDE.md).

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, Django 5.2 (function-based views) |
| API | Django REST Framework, session and token authentication |
| Database | MySQL (SQLite on PythonAnywhere) |
| Frontend | Django templates, Bootstrap 5, Bootstrap Icons, custom design system |
| Quality | Ruff, djLint, coverage.py, pre-commit, GitHub Actions, Dependabot |

## Getting started

Requirements: Python 3.11+ and MySQL 8 (or the MariaDB that ships with XAMPP).

```bash
git clone https://github.com/kh-ibrahim4/EduLink.git edulink
cd edulink
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On Linux or macOS activate with `source .venv/bin/activate`.

Create the database:

```sql
CREATE DATABASE edulink CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Copy `.env.example` to `.env`, then set the values:

| Variable | Meaning |
|---|---|
| `SECRET_KEY` | Django secret key (required) |
| `DEBUG` | `True` for development only |
| `ALLOWED_HOSTS` | Comma-separated host names |
| `DB_ENGINE` | `mysql` or `sqlite` |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | MySQL connection |
| `DB_MARIADB_104` | `True` when using XAMPP's MariaDB 10.4 |

```bash
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

## Demo accounts

Created by `python manage.py seed_demo`. Password for all of them: `EduLink@2026`

| Username | Role |
|---|---|
| `admin` | Administrator (`/admin/`) |
| `tutor` | Approved tutor |
| `pending_tutor` | Tutor waiting for approval |
| `student` | Student |

## Database design

![Entity relationship diagram](docs/ERD.png)

More in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## REST API

| Method | Path | Description | Permission |
|---|---|---|---|
| GET | `/api/courses/` | Published courses | Public |
| GET | `/api/courses/{id}/` | Course details with its lessons | Public |
| GET, POST | `/api/bookings/` | Own bookings / create a booking | Student |
| POST | `/api/token/` | Get an authentication token | Any user |

```bash
curl http://127.0.0.1:8000/api/courses/1/
curl -X POST http://127.0.0.1:8000/api/token/ -d "username=student&password=EduLink@2026"
curl -H "Authorization: Token <token>" http://127.0.0.1:8000/api/bookings/
```

Full reference: [docs/API.md](docs/API.md).

## Quality

```bash
pip install -r requirements-dev.txt
coverage run manage.py test
coverage report
ruff check .
djlint templates --lint
```

64 automated tests, 96% coverage. GitHub Actions runs the linters and the tests against MySQL on every push.

## Project structure

```
config/        settings and root URLs
accounts/      profiles, registration, role decorator, middleware
courses/       categories, courses, lessons, enrollments, favorites
tutoring/      time slots, bookings, reviews
api/           REST API
templates/     HTML templates (all inherit from base.html)
static/        CSS and logo
tests/         automated tests
docs/          guides, diagrams and screenshots
.github/       CI workflow, Dependabot, issue and pull request templates
```

## Documentation

| Document | Content |
|---|---|
| [User guide](docs/USER_GUIDE.md) | Every page, by role, with screenshots |
| [Architecture](docs/ARCHITECTURE.md) | Apps, request flow, data model, design decisions |
| [Business rules](docs/BUSINESS_RULES.md) | BR-1 to BR-10 and the booking lifecycle |
| [REST API](docs/API.md) | Endpoints, examples, status codes |
| [Testing](docs/TESTING.md) | Test layout and quality tools |
| [Deployment](docs/DEPLOYMENT.md) | PythonAnywhere steps |
| [Contributing](CONTRIBUTING.md) | Branches, commits and checks |
