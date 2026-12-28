# Architecture

## Apps

| App | Responsibility | Models |
|---|---|---|
| `accounts` | Registration, login, profiles, roles | `Profile` |
| `courses` | Catalogue, lessons, enrollment, progress, favorites | `Category`, `Course`, `Lesson`, `Enrollment` |
| `tutoring` | Time slots, bookings, reviews, tutor dashboard | `AvailabilitySlot`, `Booking`, `Review` |
| `api` | JSON endpoints, serializers, permissions | none |

## Request flow: booking a session

```mermaid
sequenceDiagram
    actor S as Student
    participant V as View (tutoring.views.book)
    participant M as Booking.book()
    participant D as Database
    S->>V: POST /tutors/{id}/book/ with CSRF token
    V->>V: student_required, BookingForm
    V->>M: book(student, slot_id, note)
    M->>D: SELECT the slot FOR UPDATE
    M->>M: approved tutor, not started, not booked
    M->>D: INSERT booking (pending)
    V-->>S: redirect with a success or error message
```

The website and the API both call `Booking.book()`, so the rules are written once.

## Data model

![Entity relationship diagram](ERD.png)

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

## Design decisions

| Decision | Reason |
|---|---|
| `Profile` linked one-to-one to Django's `User` | Keeps the built-in authentication untouched |
| `Booking.slot` is a foreign key, not one-to-one | A cancelled slot can be booked again and history is kept |
| `select_for_update()` inside a transaction | Two students cannot book the same slot at the same moment |
| `Course.objects.visible()` | One definition of "public course" for pages and API |
| Favorites in the session | No extra table for a temporary choice |
| Settings read from `.env` | Secrets never reach the repository |
| `config/mariadb104.py` | Lets Django 5.2 run on XAMPP's MariaDB 10.4; enabled only by `DB_MARIADB_104` |

## Security

- Django authentication with password validators.
- CSRF protection on forms; status changes and logout accept POST only.
- Role checks with `role_required` and `IsStudent`; ownership checked in every query.
- `next` redirects are validated against the current host.
- Secure cookies when `DEBUG=False`.
