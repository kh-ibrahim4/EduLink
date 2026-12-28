# User guide

Screenshots use the demo data from `python manage.py seed_demo`, with a few extra records.

- [Visitor](#visitor)
- [Student](#student)
- [Tutor](#tutor)
- [Admin](#admin)
- [Dark theme](#dark-theme)
- [Mobile](#mobile)

## Visitor

### Home

`/`

The latest published courses, with shortcuts to the catalogue and the tutors.

<img src="screenshots/visitor-home.jpg" alt="Home" width="760">

### Courses

`/courses/`

All published courses of approved tutors, six per page.

<img src="screenshots/visitor-courses.jpg" alt="Courses" width="760">

### Search and filter

`/courses/?q=django&level=beginner`

Search by text and filter by category and level. The filters stay while moving between pages.

<img src="screenshots/visitor-search.jpg" alt="Search and filter" width="760">

### Course details

`/courses/<id>/`

Lessons are locked until the visitor logs in and enrolls.

<img src="screenshots/visitor-course.jpg" alt="Course details" width="760">

### Tutors

`/tutors/`

Approved tutors with their specialization, rating and hourly rate. Searchable by name or specialization.

<img src="screenshots/visitor-tutors.jpg" alt="Tutors" width="760">

### Sign up

`/accounts/register/`

Choose *student* or *tutor*. A tutor must give a specialization and an hourly rate, then wait for approval.

<img src="screenshots/visitor-register.jpg" alt="Sign up" width="760">

### Log in

`/accounts/login/`

After logging in, the user returns to the page they asked for.

<img src="screenshots/visitor-login.jpg" alt="Log in" width="760">

## Student

### Enrolled course

`/courses/<id>/`

Progress bar, completed lessons, a favorite button and a shortcut to book the tutor.

<img src="screenshots/student-course.jpg" alt="Enrolled course" width="760">

### Lesson

`/lessons/<id>/`

Read the lesson, move to the previous or next one, and mark it as completed.

<img src="screenshots/student-lesson.jpg" alt="Lesson" width="760">

### My learning

`/my-courses/`

Enrolled courses with the progress of each.

<img src="screenshots/student-my-courses.jpg" alt="My learning" width="760">

### Favorites

`/favorites/`

Favorite courses are stored in the session, so they are cleared on logout.

<img src="screenshots/student-favorites.jpg" alt="Favorites" width="760">

### Book a session

`/tutors/<id>/`

Free time slots, an optional note, the tutor's reviews and courses.

<img src="screenshots/student-tutor.jpg" alt="Book a session" width="760">

### My bookings

`/my-bookings/`

Status of every booking. Cancel before the session starts, or review it after it is done.

<img src="screenshots/student-bookings.jpg" alt="My bookings" width="760">

### Review

`/bookings/<id>/review/`

A rating from 1 to 5 and a comment, once per completed session.

<img src="screenshots/student-review.jpg" alt="Review" width="760">

### Profile

`/accounts/profile/`

Edit name, email, phone and bio.

<img src="screenshots/student-profile.jpg" alt="Profile" width="760">

## Tutor

### Dashboard

`/teach/dashboard/`

Number of courses and bookings, average rating, and bookings by status.

<img src="screenshots/tutor-dashboard.jpg" alt="Dashboard" width="760">

### My courses

`/teach/courses/`

Own courses with lesson and student counts.

<img src="screenshots/tutor-courses.jpg" alt="My courses" width="760">

### New course

`/teach/courses/new/`

A course stays a draft until *Is published* is checked. Lessons are added from the course page.

<img src="screenshots/tutor-course-form.jpg" alt="New course" width="760">

### My times

`/teach/slots/`

Add available times. Booked times cannot be edited or deleted, and times cannot overlap.

<img src="screenshots/tutor-slots.jpg" alt="My times" width="760">

### Bookings

`/teach/bookings/`

Accept or reject requests. *Mark as done* appears after the session ends.

<img src="screenshots/tutor-bookings.jpg" alt="Bookings" width="760">

## Admin

### Administration

`/admin/`

All models in one panel.

<img src="screenshots/admin-home.jpg" alt="Administration" width="760">

### Approve tutors

`/admin/accounts/profile/`

Select tutors and run **Approve selected tutors**. Unapproved tutors stay hidden.

<img src="screenshots/admin-tutors.jpg" alt="Approve tutors" width="760">

### Courses

`/admin/courses/course/`

Search, and filter by publication, level and category.

<img src="screenshots/admin-courses.jpg" alt="Courses" width="760">

## Dark theme

The button in the top bar switches between light and dark. The choice is remembered in the browser, and the first
visit follows the system setting.

<img src="screenshots/dark-home.jpg" alt="Home in dark theme" width="760">

## Mobile

| Home | Bookings | Dashboard |
|---|---|---|
| <img src="screenshots/mobile-home.jpg" alt="Home on a phone" width="240"> | <img src="screenshots/mobile-bookings.jpg" alt="Bookings on a phone" width="240"> | <img src="screenshots/mobile-dashboard.jpg" alt="Dashboard on a phone" width="240"> |
