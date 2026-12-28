from datetime import datetime, time, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from accounts.models import Profile
from courses.models import Category, Course, Lesson
from tutoring.models import AvailabilitySlot, Booking

PASSWORD = 'Test-pass-123'


def make_user(username, role='student', **profile):
    user = User.objects.create_user(username, f'{username}@example.com', PASSWORD)
    Profile.objects.create(user=user, role=role, **profile)
    return user


def make_tutor(username, approved=True):
    return make_user(username, 'tutor', is_approved=approved, specialization='Python', hourly_rate=20)


def future_date(days=3):
    return timezone.localdate() + timedelta(days=days)


class BaseTestCase(TestCase):
    """Shared data: two approved tutors, one pending tutor, two students."""

    @classmethod
    def setUpTestData(cls):
        cls.tutor = make_tutor('tutor')
        cls.other_tutor = make_tutor('other_tutor')
        cls.pending_tutor = make_tutor('pending_tutor', approved=False)
        cls.student = make_user('student')
        cls.other_student = make_user('other_student')

        cls.category = Category.objects.create(name='Web')
        cls.course = cls.make_course(cls.tutor, 'Django Basics')
        cls.lesson1 = Lesson.objects.create(course=cls.course, title='One', content='a', order=1)
        cls.lesson2 = Lesson.objects.create(course=cls.course, title='Two', content='b', order=2)
        cls.slot = cls.make_slot(cls.tutor)

    @classmethod
    def make_course(cls, tutor, title, published=True):
        return Course.objects.create(
            tutor=tutor, category=cls.category, title=title, description='text', is_published=published
        )

    @staticmethod
    def make_slot(tutor, days=3, start=10, end=11):
        return AvailabilitySlot.objects.create(
            tutor=tutor, date=future_date(days), start_time=time(start), end_time=time(end)
        )

    def make_past_booking(self, status=Booking.Status.CONFIRMED):
        slot = self.make_slot(self.tutor, days=-2)
        return Booking.objects.create(student=self.student, slot=slot, status=status)

    def login(self, user):
        self.client.force_login(user)
