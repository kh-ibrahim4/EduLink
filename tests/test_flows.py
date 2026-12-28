from io import StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from courses.models import Course, Lesson
from courses.templatetags.edulink_extras import rating_stars
from tutoring.models import AvailabilitySlot

from .base import PASSWORD, BaseTestCase, future_date


class SeedDemoTests(TestCase):
    def test_seed_demo_can_run_twice(self):
        call_command('seed_demo', stdout=StringIO())
        call_command('seed_demo', stdout=StringIO())

        self.assertEqual(User.objects.count(), 4)
        self.assertEqual(Course.objects.count(), 7)


class AccountFlowTests(BaseTestCase):
    def test_login_follows_a_safe_next_url_only(self):
        url = reverse('accounts:login')
        data = {'username': 'student', 'password': PASSWORD}

        response = self.client.post(url, {**data, 'next': reverse('courses:my_courses')})
        self.assertRedirects(response, reverse('courses:my_courses'))

        self.client.logout()
        response = self.client.post(url, {**data, 'next': 'https://evil.example.com/'})
        self.assertRedirects(response, reverse('courses:home'))

    def test_logout(self):
        self.login(self.student)
        self.client.post(reverse('accounts:logout'))

        self.assertNotIn('_auth_user_id', self.client.session)

    def test_tutor_updates_profile(self):
        self.login(self.tutor)
        data = {
            'first_name': 'New',
            'last_name': 'Name',
            'email': 'new@example.com',
            'specialization': 'Django',
            'hourly_rate': '30',
        }
        response = self.client.post(reverse('accounts:profile'), data)

        self.assertRedirects(response, reverse('accounts:profile'))
        self.tutor.profile.refresh_from_db()
        self.assertEqual(self.tutor.profile.specialization, 'Django')


class TutorContentFlowTests(BaseTestCase):
    def setUp(self):
        self.login(self.tutor)

    def course_data(self, **changes):
        data = {'title': 'Flask Basics', 'category': self.category.pk, 'level': 'beginner', 'price': '0'}
        return {**data, 'description': 'text', **changes}

    def test_course_create_edit_delete(self):
        self.client.post(reverse('courses:course_create'), self.course_data())
        course = Course.objects.get(title='Flask Basics')

        self.client.post(reverse('courses:course_edit', args=[course.pk]), self.course_data(title='Flask Advanced'))
        course.refresh_from_db()
        self.assertEqual(course.title, 'Flask Advanced')

        self.client.post(reverse('courses:course_delete', args=[course.pk]))
        self.assertFalse(Course.objects.filter(pk=course.pk).exists())

    def test_short_course_title_is_rejected(self):
        response = self.client.post(reverse('courses:course_create'), self.course_data(title='abc'))

        self.assertContains(response, 'at least 5 characters')

    def test_lesson_create_edit_delete(self):
        data = {'title': 'Three', 'order': 3, 'content': 'c'}
        self.client.post(reverse('courses:lesson_create', args=[self.course.pk]), data)
        lesson = Lesson.objects.get(title='Three')

        self.client.post(reverse('courses:lesson_edit', args=[lesson.pk]), {**data, 'title': 'Third'})
        lesson.refresh_from_db()
        self.assertEqual(lesson.title, 'Third')

        self.client.post(reverse('courses:lesson_delete', args=[lesson.pk]))
        self.assertFalse(Lesson.objects.filter(pk=lesson.pk).exists())

    def test_slot_edit_and_delete(self):
        data = {'date': future_date(5), 'start_time': '12:00', 'end_time': '13:00'}
        self.client.post(reverse('tutoring:slot_edit', args=[self.slot.pk]), data)
        self.slot.refresh_from_db()
        self.assertEqual(self.slot.start_time.hour, 12)

        self.client.post(reverse('tutoring:slot_delete', args=[self.slot.pk]))
        self.assertFalse(AvailabilitySlot.objects.filter(pk=self.slot.pk).exists())


class RatingStarsTests(TestCase):
    def test_stars_are_rounded(self):
        self.assertEqual(rating_stars(3.6).count('bi-star-fill'), 4)
        self.assertEqual(rating_stars(None), 'No ratings yet')
