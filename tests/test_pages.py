from django.contrib.auth.models import User
from django.urls import reverse

from accounts.models import Profile
from courses.models import Course, Enrollment
from tutoring.models import AvailabilitySlot, Booking

from .base import PASSWORD, BaseTestCase, future_date


class AccountTests(BaseTestCase):
    def register(self, **extra):
        data = {
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'new@example.com',
            'password1': PASSWORD,
            'password2': PASSWORD,
            **extra,
        }
        return self.client.post(reverse('accounts:register'), data)

    def test_new_tutor_is_unapproved(self):
        self.register(role='tutor', specialization='Math', hourly_rate='10', is_approved='on')
        profile = Profile.objects.get(user__username='newuser')
        self.assertTrue(profile.is_tutor)
        self.assertFalse(profile.is_approved)

    def test_tutor_needs_specialization_and_rate(self):
        response = self.register(role='tutor')
        self.assertContains(response, 'Tutors must enter a specialization.')
        self.assertFalse(User.objects.filter(username='newuser').exists())

    def test_cannot_register_as_admin(self):
        self.register(role='admin')
        self.assertFalse(User.objects.filter(username='newuser').exists())

    def test_login_ignores_external_next(self):
        response = self.client.post(
            reverse('accounts:login'), {'username': 'student', 'password': PASSWORD, 'next': 'https://evil.example'}
        )
        self.assertEqual(response.url, reverse('courses:home'))

    def test_logout_needs_post(self):
        self.login(self.student)
        self.assertEqual(self.client.get(reverse('accounts:logout')).status_code, 405)

    def test_middleware_records_last_activity(self):
        self.login(self.student)
        self.client.get(reverse('courses:home'))
        self.assertIsNotNone(Profile.objects.get(user=self.student).last_activity)


class CourseTests(BaseTestCase):
    def test_search_filter_and_pagination(self):
        for number in range(8):
            self.make_course(self.tutor, f'Python {number}')
        url = reverse('courses:course_list')
        response = self.client.get(url, {'q': 'python', 'category': self.category.pk, 'level': 'beginner'})
        self.assertEqual(response.context['page'].paginator.count, 8)
        self.assertEqual(len(response.context['page']), 6)
        self.assertContains(response, 'q=python')

    def test_favorites_are_stored_in_session(self):
        self.login(self.student)
        self.client.post(reverse('courses:toggle_favorite', args=[self.course.pk]))
        self.assertEqual(self.client.session['favorite_courses'], [self.course.pk])
        self.assertContains(self.client.get(reverse('courses:favorites')), self.course.title)

    def test_lessons_need_enrollment(self):
        url = reverse('courses:lesson_detail', args=[self.lesson1.pk])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.login(self.student)
        self.assertEqual(self.client.get(url).status_code, 302)
        Enrollment.objects.create(student=self.student, course=self.course)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_tutor_creates_course_and_lesson(self):
        self.login(self.tutor)
        data = {
            'title': 'New course',
            'category': self.category.pk,
            'level': 'beginner',
            'price': '5',
            'description': 'd',
        }
        self.client.post(reverse('courses:course_create'), data)
        course = Course.objects.get(title='New course')
        self.assertEqual(course.tutor, self.tutor)
        url = reverse('courses:lesson_create', args=[course.pk])
        self.client.post(url, {'title': 'L', 'order': 1, 'content': 'c'})
        response = self.client.post(url, {'title': 'M', 'order': 1, 'content': 'c'})
        self.assertContains(response, 'already has this order')
        self.assertEqual(course.lessons.count(), 1)


class PageSmokeTests(BaseTestCase):
    def assert_ok(self, *urls):
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_public_pages(self):
        self.assert_ok(
            reverse('courses:home'),
            reverse('courses:course_list'),
            reverse('courses:course_detail', args=[self.course.pk]),
            reverse('tutoring:tutor_list'),
            reverse('tutoring:tutor_detail', args=[self.tutor.pk]),
            reverse('accounts:login'),
            reverse('accounts:register'),
        )

    def test_student_pages(self):
        Enrollment.objects.create(student=self.student, course=self.course)
        done = self.make_past_booking('done')
        Booking.book(self.student, self.slot.pk)
        self.login(self.student)
        self.assert_ok(
            reverse('courses:my_courses'),
            reverse('courses:favorites'),
            reverse('tutoring:my_bookings'),
            reverse('courses:course_detail', args=[self.course.pk]),
            reverse('courses:lesson_detail', args=[self.lesson1.pk]),
            reverse('tutoring:review_create', args=[done.pk]),
            reverse('tutoring:tutor_detail', args=[self.tutor.pk]),
            reverse('accounts:profile'),
        )

    def test_tutor_pages(self):
        Booking.book(self.student, self.slot.pk)
        free = self.make_slot(self.tutor, days=6)
        self.login(self.tutor)
        self.assert_ok(
            reverse('tutoring:dashboard'),
            reverse('tutoring:slot_list'),
            reverse('tutoring:tutor_bookings'),
            reverse('tutoring:slot_edit', args=[free.pk]),
            reverse('tutoring:slot_delete', args=[free.pk]),
            reverse('courses:tutor_courses'),
            reverse('courses:course_create'),
            reverse('courses:course_edit', args=[self.course.pk]),
            reverse('courses:course_delete', args=[self.course.pk]),
            reverse('courses:course_detail', args=[self.course.pk]),
            reverse('courses:lesson_create', args=[self.course.pk]),
            reverse('courses:lesson_edit', args=[self.lesson1.pk]),
            reverse('courses:lesson_delete', args=[self.lesson1.pk]),
            reverse('accounts:profile'),
        )

    def test_booking_through_the_website(self):
        self.login(self.student)
        url = reverse('tutoring:book', args=[self.tutor.pk])
        self.client.post(url, {'slot': self.slot.pk, 'note': 'help'})
        self.assertEqual(Booking.objects.get().note, 'help')

    def test_booked_slot_cannot_be_edited_or_deleted(self):
        Booking.book(self.student, self.slot.pk)
        self.login(self.tutor)
        self.client.post(reverse('tutoring:slot_delete', args=[self.slot.pk]))
        data = {'date': future_date(9), 'start_time': '10:00', 'end_time': '11:00'}
        self.client.post(reverse('tutoring:slot_edit', args=[self.slot.pk]), data)
        self.assertEqual(AvailabilitySlot.objects.get(pk=self.slot.pk).date, future_date(3))


class AdminTests(BaseTestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser('boss', 'boss@example.com', PASSWORD))

    def test_approve_action(self):
        url = reverse('admin:accounts_profile_changelist')
        data = {'action': 'approve_tutors', '_selected_action': [self.pending_tutor.profile.pk]}
        self.client.post(url, data)
        self.assertTrue(Profile.objects.get(user=self.pending_tutor).is_approved)

    def test_admin_lists_open(self):
        Enrollment.objects.create(student=self.student, course=self.course)
        self.make_past_booking('done')
        for name in [
            'accounts_profile',
            'courses_category',
            'courses_course',
            'courses_enrollment',
            'tutoring_availabilityslot',
            'tutoring_booking',
            'tutoring_review',
        ]:
            response = self.client.get(reverse(f'admin:{name}_changelist'), {'q': 'a'})
            self.assertEqual(response.status_code, 200, name)

    def test_admin_cannot_change_booking_status(self):
        booking = self.make_past_booking('done')
        url = reverse('admin:tutoring_booking_change', args=[booking.pk])
        self.client.post(url, {'status': 'pending', 'note': 'x'})
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'done')

    def test_admin_rejects_a_student_as_course_tutor(self):
        data = {
            'title': 'Wrong owner',
            'tutor': self.student.pk,
            'category': self.category.pk,
            'level': 'beginner',
            'price': '0',
            'description': 'd',
            'lessons-TOTAL_FORMS': 0,
            'lessons-INITIAL_FORMS': 0,
        }
        self.client.post(reverse('admin:courses_course_add'), data)
        self.assertFalse(Course.objects.filter(title='Wrong owner').exists())
