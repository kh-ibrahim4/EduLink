# REST API

Base URL: `http://127.0.0.1:8000`. Lists are paginated (10 per page, `?page=2`).

## Courses (public)

```bash
curl http://127.0.0.1:8000/api/courses/
curl http://127.0.0.1:8000/api/courses/1/
```

```json
{
  "id": 1,
  "title": "Django for Beginners",
  "description": "Django for Beginners: a practical course with short, clear lessons and examples.",
  "level": "beginner",
  "price": "0.00",
  "category": "Web Development",
  "tutor": "Sara Nasser",
  "created_at": "2026-12-28T12:27:26+02:00",
  "lessons": [{"id": 1, "title": "Introduction", "order": 1}]
}
```

`lessons` appears only in the details endpoint. Drafts and courses of unapproved tutors return `404`.

## Authentication

```bash
curl -X POST http://127.0.0.1:8000/api/token/ -d "username=student&password=EduLink@2026"
```

## Bookings (students only)

```bash
curl -H "Authorization: Token <token>" http://127.0.0.1:8000/api/bookings/

curl -X POST http://127.0.0.1:8000/api/bookings/ \
  -H "Authorization: Token <token>" \
  -H "Content-Type: application/json" \
  -d '{"slot": 2, "note": "I need help with models"}'
```

Free slot ids are the ones listed on the tutor's page on the website.

| Status | Meaning |
|---|---|
| `200` / `201` | Success |
| `400` | A business rule was broken (slot booked, in the past, tutor not approved) |
| `403` | Not logged in, or not a student |
| `404` | Course not found or not published |

## Browsable API

DRF renders each endpoint in the browser as well:

![Course details in the browsable API](screenshots/api-courses.jpg)
