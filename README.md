# EduLink

**An integrated educational platform:** recorded courses and private tutoring sessions in one place.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-3.18-A30000)
![MySQL](https://img.shields.io/badge/MySQL-database-4479A1?logo=mysql&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white)

Final project for *Advanced Web Programming (Django)*, Faculty of Information Technology,
The Islamic University. Supervised by Eng. Alaa Emad Al-Hout, 2026-2027.

| Home | Course and progress |
|---|---|
| ![Home page](docs/screenshots/home.jpg) | ![Course page](docs/screenshots/course.jpg) |

| Tutor bookings | Mobile dashboard |
|---|---|
| ![Bookings page](docs/screenshots/bookings.jpg) | <img src="docs/screenshots/mobile.jpg" alt="Mobile dashboard" width="180"> |

## Features

| Role | What they can do |
|---|---|
| **Visitor** | Browse published courses and approved tutors |
| **Student** | Search, filter and enroll in courses, track progress, save favorites, book and cancel sessions, review tutors |
| **Tutor** | Manage own courses, lessons and time slots, accept or reject bookings, mark sessions done, see a dashboard |
| **Admin** | Approve tutors (admin action), manage categories, courses, bookings and reviews |

Also included: a REST API with token authentication, a last-activity middleware, a custom
`role_required` decorator, a custom `rating_stars` template filter and a responsive design.

## Getting started

Requirements: Python 3.11+ and MySQL 8 (or the MariaDB that ships with XAMPP).

```bash
git clone <repository-url> edulink
cd edulink
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Create the database:

```sql
CREATE DATABASE edulink CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Copy `.env.example` to `.env`, then set `SECRET_KEY` and your database password.
With XAMPP's MariaDB 10.4 also set `DB_MARIADB_104=True`.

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

```mermaid
erDiagram
    USER ||--o| PROFILE : has
    USER ||--o{ COURSE : teaches
    USER ||--o{ ENROLLMENT : makes
    USER ||--o{ AVAILABILITY_SLOT : publishes
    USER ||--o{ BOOKING : requests
    CATEGORY ||--o{ COURSE : groups
    COURSE ||--o{ LESSON : contains
    COURSE ||--o{ ENROLLMENT : has
    ENROLLMENT }o--o{ LESSON : completed_lessons
    AVAILABILITY_SLOT ||--o{ BOOKING : receives
    BOOKING ||--o| REVIEW : gets

    PROFILE {
        int user_id FK
        string role "student | tutor"
        bool is_approved
        string specialization
        decimal hourly_rate
        datetime last_activity
    }
    CATEGORY {
        string name UK
    }
    COURSE {
        int tutor_id FK
        int category_id FK
        string title
        text description
        string level
        decimal price
        bool is_published
    }
    LESSON {
        int course_id FK
        string title
        text content
        int order
    }
    ENROLLMENT {
        int student_id FK
        int course_id FK
        datetime enrolled_at
    }
    AVAILABILITY_SLOT {
        int tutor_id FK
        date date
        time start_time
        time end_time
    }
    BOOKING {
        int student_id FK
        int slot_id FK
        string status "pending | confirmed | cancelled | done"
        text note
    }
    REVIEW {
        int booking_id FK
        int rating "1 to 5"
        text comment
    }
```

A slot can have several bookings over time, but only one that is not cancelled.

## REST API

| Method | Path | Description | Permission |
|---|---|---|---|
| GET | `/api/courses/` | Published courses | Public |
| GET | `/api/courses/{id}/` | Course details with its lessons | Public |
| GET, POST | `/api/bookings/` | Own bookings / create a booking | Student |
| POST | `/api/token/` | Get an authentication token | Any user |

```bash
# Public: list published courses, then one course with its lessons
curl http://127.0.0.1:8000/api/courses/
curl http://127.0.0.1:8000/api/courses/1/

# Get a token for the demo student
curl -X POST http://127.0.0.1:8000/api/token/ -d "username=student&password=EduLink@2026"

# Student: list own bookings, then book a free slot
curl -H "Authorization: Token <token>" http://127.0.0.1:8000/api/bookings/
curl -X POST http://127.0.0.1:8000/api/bookings/ -H "Authorization: Token <token>" -d "slot=2&note=Help with models"
```

Examples for every endpoint are in [docs/API.md](docs/API.md).

## Project structure

```
config/      settings and root URLs
accounts/    profiles, registration, role decorator, middleware
courses/     categories, courses, lessons, enrollments, favorites
tutoring/    time slots, bookings, reviews
api/         REST API
templates/   HTML templates (all inherit from base.html)
static/      CSS and logo
tests/       automated tests
docs/        business rules, API and deployment guides
```

## Tests

```bash
python manage.py test
```

Every business rule has its own tests. See [docs/BUSINESS_RULES.md](docs/BUSINESS_RULES.md).

## Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for PythonAnywhere.
