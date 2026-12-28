# Business rules

Every rule is enforced on the server, not only by hiding buttons.
Tests are in [`tests/test_business_rules.py`](../tests/test_business_rules.py).

| Code | Rule | Where it is enforced | Test class |
|---|---|---|---|
| BR-1 | Unapproved tutors are hidden and receive no bookings | `Course.objects.visible()`, `approved_tutors()`, `Booking.book()` | `BR1ApprovedTutorsOnly` |
| BR-2 | No double enrollment | `unique_enrollment` constraint, `enroll` view | `BR2NoDoubleEnrollment` |
| BR-3 | Progress = completed / total x 100 | `Enrollment.progress` | `BR3Progress` |
| BR-4 | A slot is not in the past and ends after it starts | `AvailabilitySlot.clean()` | `BR4SlotTimes` |
| BR-5 | Slots of one tutor do not overlap | `AvailabilitySlot.clean()` | `BR5NoOverlap` |
| BR-6 | A slot is booked once, is free again after cancellation, and cannot be booked after it starts | `Booking.book()` (row lock), `Booking.clean()` | `BR6BookOnce` |
| BR-7 | Only allowed status transitions | `Booking.TRANSITIONS`, `Booking.change_status()` | `BR7Transitions` |
| BR-8 | Review only after `done`, one per booking | `Review.booking` one-to-one, `Review.clean()`, `review_create` view | `BR8Reviews` |
| BR-9 | Permissions by role | `role_required` decorator, `IsStudent` permission | `BR9Roles` |
| BR-10 | Users work only with their own data | owner filters in `get_object_or_404()` and querysets | `BR10OwnDataOnly` |

## Booking lifecycle

```mermaid
stateDiagram-v2
    [*] --> pending: student books
    pending --> confirmed: tutor
    pending --> cancelled: student or tutor
    confirmed --> done: tutor, after the session ends
    confirmed --> cancelled: student or tutor, before the session starts
    done --> [*]
    cancelled --> [*]
```
