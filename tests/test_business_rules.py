"""One test class for every business rule in the project document."""
from datetime import time
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse

from courses.models import Course, Enrollment, Lesson
from tutoring.models import AvailabilitySlot, Booking, Review

from .base import BaseTestCase, future_date


class BR1ApprovedTutorsOnly(BaseTestCase):
    def test_pending_tutor_is_hidden(self):
        response = self.client.get(reverse('tutoring:tutor_list'))
        self.assertNotIn(self.pending_tutor, response.context['page'])
        url = reverse('tutoring:tutor_detail', args=[self.pending_tutor.pk])
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_pending_tutor_courses_are_hidden(self):
        course = self.make_course(self.pending_tutor, 'Hidden course')
        self.assertNotIn(course, Course.objects.visible())
        url = reverse('courses:course_detail', args=[course.pk])
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_pending_tutor_cannot_receive_bookings(self):
        slot = self.make_slot(self.pending_tutor)
        with self.assertRaises(ValidationError):
            Booking.book(self.student, slot.pk)


class BR2NoDoubleEnrollment(BaseTestCase):
    def test_enroll_twice(self):
        self.login(self.student)
        url = reverse('courses:enroll', args=[self.course.pk])
        self.client.post(url)
        response = self.client.post(url, follow=True)
        self.assertContains(response, 'already enrolled')
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_database_constraint(self):
        Enrollment.objects.create(student=self.student, course=self.course)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Enrollment.objects.create(student=self.student, course=self.course)


class BR3Progress(BaseTestCase):
    def test_progress_percentage(self):
        enrollment = Enrollment.objects.create(student=self.student, course=self.course)
        self.assertEqual(enrollment.progress, 0)
        self.login(self.student)
        self.client.post(reverse('courses:toggle_lesson', args=[self.lesson1.pk]))
        self.assertEqual(enrollment.progress, 50)
        self.client.post(reverse('courses:toggle_lesson', args=[self.lesson2.pk]))
        self.assertEqual(enrollment.progress, 100)
        self.client.post(reverse('courses:toggle_lesson', args=[self.lesson2.pk]))
        self.assertEqual(enrollment.progress, 50)

    def test_course_without_lessons(self):
        course = self.make_course(self.tutor, 'Empty course')
        enrollment = Enrollment.objects.create(student=self.student, course=course)
        self.assertEqual(enrollment.progress, 0)


class BR4SlotTimes(BaseTestCase):
    def new_slot(self, days, start, end):
        return AvailabilitySlot(tutor=self.tutor, date=future_date(days), start_time=time(start), end_time=time(end))

    def test_past_slot_rejected(self):
        with self.assertRaises(ValidationError):
            self.new_slot(-1, 10, 11).full_clean()

    def test_end_must_be_after_start(self):
        for start, end in [(12, 11), (12, 12)]:
            with self.assertRaises(ValidationError):
                self.new_slot(5, start, end).full_clean()


class BR5NoOverlap(BaseTestCase):
    def test_overlap_rejected(self):
        # The existing slot is 10:00-11:00.
        for start, end in [(time(10, 30), time(11, 30)), (time(9), time(12)), (time(10), time(11))]:
            slot = AvailabilitySlot(tutor=self.tutor, date=self.slot.date, start_time=start, end_time=end)
            with self.assertRaises(ValidationError):
                slot.full_clean()

    def test_adjacent_and_other_tutor_allowed(self):
        AvailabilitySlot(tutor=self.tutor, date=self.slot.date, start_time=time(11), end_time=time(12)).full_clean()
        AvailabilitySlot(
            tutor=self.other_tutor, date=self.slot.date, start_time=time(10), end_time=time(11)
        ).full_clean()

    def test_form_shows_error(self):
        self.login(self.tutor)
        data = {'date': self.slot.date, 'start_time': '10:30', 'end_time': '11:30'}
        response = self.client.post(reverse('tutoring:slot_list'), data)
        self.assertContains(response, 'overlaps')
        self.assertEqual(self.tutor.slots.count(), 1)


class BR6BookOnce(BaseTestCase):
    def test_cannot_book_twice(self):
        Booking.book(self.student, self.slot.pk)
        with self.assertRaises(ValidationError):
            Booking.book(self.other_student, self.slot.pk)

    def test_free_again_after_cancellation(self):
        booking = Booking.book(self.student, self.slot.pk)
        booking.change_status('cancelled', self.student)
        second = Booking.book(self.other_student, self.slot.pk)
        self.assertEqual(second.status, Booking.Status.PENDING)

    def test_started_slot_cannot_be_booked(self):
        with self.assertRaises(ValidationError):
            Booking.book(self.student, self.make_slot(self.tutor, days=-1).pk)


class BR7Transitions(BaseTestCase):
    def test_normal_lifecycle(self):
        booking = Booking.book(self.student, self.slot.pk)
        booking.change_status('confirmed', self.tutor)
        with patch('django.utils.timezone.now', return_value=self.slot.ends_at):
            booking.change_status('done', self.tutor)
        self.assertEqual(booking.status, 'done')

    def test_forbidden_transitions(self):
        for old, new in [('pending', 'done'), ('done', 'pending'), ('done', 'cancelled'),
                         ('cancelled', 'confirmed'), ('confirmed', 'pending')]:
            booking = self.make_past_booking(old)
            with self.assertRaises(ValidationError, msg=f'{old} -> {new}'):
                booking.change_status(new, self.tutor)
            booking.delete()
            booking.slot.delete()

    def test_who_is_authorized(self):
        booking = Booking.book(self.student, self.slot.pk)
        with self.assertRaises(ValidationError):
            booking.change_status('confirmed', self.student)
        booking.change_status('confirmed', self.tutor)
        with self.assertRaises(ValidationError):  # the session has not ended
            booking.change_status('done', self.tutor)

    def test_confirmed_cannot_be_cancelled_after_start(self):
        booking = self.make_past_booking()
        with self.assertRaises(ValidationError):
            booking.change_status('cancelled', self.student)

    def test_admin_validation_rejects_bad_transition(self):
        booking = self.make_past_booking('done')
        booking.status = 'pending'
        with self.assertRaises(ValidationError):
            booking.full_clean()

    def test_clear_error_message_in_view(self):
        booking = self.make_past_booking('done')
        self.login(self.tutor)
        url = reverse('tutoring:change_status', args=[booking.pk])
        response = self.client.post(url, {'status': 'pending'}, follow=True)
        self.assertContains(response, 'cannot change from')


class BR8Reviews(BaseTestCase):
    def test_review_only_after_done(self):
        booking = self.make_past_booking('confirmed')
        with self.assertRaises(ValidationError):
            Review(booking=booking, rating=5).full_clean()
        self.login(self.student)
        self.client.post(reverse('tutoring:review_create', args=[booking.pk]), {'rating': 5})
        self.assertEqual(Review.objects.count(), 0)

    def test_one_review_per_booking(self):
        booking = self.make_past_booking('done')
        self.login(self.student)
        url = reverse('tutoring:review_create', args=[booking.pk])
        self.client.post(url, {'rating': 4, 'comment': 'good'})
        self.client.post(url, {'rating': 1})
        self.assertEqual(Review.objects.get().rating, 4)

    def test_rating_range(self):
        booking = self.make_past_booking('done')
        for rating in (0, 6):
            with self.assertRaises(ValidationError):
                Review(booking=booking, rating=rating).full_clean()


class BR9Roles(BaseTestCase):
    def test_visitor_is_redirected_to_login(self):
        for url in [reverse('courses:enroll', args=[self.course.pk]),
                    reverse('tutoring:book', args=[self.tutor.pk])]:
            response = self.client.post(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn('/accounts/login/', response.url)

    def test_tutor_cannot_use_student_pages(self):
        self.login(self.tutor)
        self.assertEqual(self.client.post(reverse('courses:enroll', args=[self.course.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse('tutoring:book', args=[self.other_tutor.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('tutoring:my_bookings')).status_code, 403)
        with self.assertRaises(ValidationError):
            Booking.book(self.other_tutor, self.slot.pk)

    def test_student_cannot_use_tutor_pages(self):
        self.login(self.student)
        for name in ['courses:course_create', 'courses:tutor_courses', 'tutoring:slot_list',
                     'tutoring:dashboard', 'tutoring:tutor_bookings']:
            self.assertEqual(self.client.get(reverse(name)).status_code, 403, name)


class BR10OwnDataOnly(BaseTestCase):
    def test_tutor_cannot_touch_others_data(self):
        self.login(self.other_tutor)
        for name, obj in [('courses:course_edit', self.course), ('courses:course_delete', self.course),
                          ('courses:lesson_edit', self.lesson1), ('courses:lesson_delete', self.lesson1),
                          ('tutoring:slot_edit', self.slot), ('tutoring:slot_delete', self.slot)]:
            self.assertEqual(self.client.post(reverse(name, args=[obj.pk])).status_code, 404, name)
        url = reverse('courses:lesson_create', args=[self.course.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertTrue(Lesson.objects.filter(pk=self.lesson1.pk).exists())

    def test_users_see_and_change_only_their_bookings(self):
        booking = Booking.book(self.student, self.slot.pk)
        self.login(self.other_student)
        response = self.client.get(reverse('tutoring:my_bookings'))
        self.assertEqual(len(response.context['bookings']), 0)
        url = reverse('tutoring:change_status', args=[booking.pk])
        self.assertEqual(self.client.post(url, {'status': 'cancelled'}).status_code, 404)
