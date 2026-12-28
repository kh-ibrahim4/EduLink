from datetime import time, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import Profile
from courses.models import Category, Course, Enrollment, Lesson
from tutoring.models import AvailabilitySlot, Booking, Review

PASSWORD = 'EduLink@2026'

COURSES = [
    ('Django for Beginners', 'Web Development', 'beginner', 0, 'tutor'),
    ('REST APIs with DRF', 'Web Development', 'intermediate', 35, 'tutor'),
    ('Python Fundamentals', 'Programming', 'beginner', 20, 'tutor'),
    ('MySQL Database Design', 'Databases', 'intermediate', 30, 'tutor'),
    ('Advanced Django ORM', 'Web Development', 'advanced', 45, 'tutor'),
    ('Git and GitHub', 'Tools', 'beginner', 0, 'tutor'),
    ('Data Structures', 'Programming', 'intermediate', 25, 'tutor'),
]


class Command(BaseCommand):
    help = 'Create demo accounts and data. Safe to run more than once.'

    def make_user(self, username, first_name, last_name, **profile):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={'first_name': first_name, 'last_name': last_name, 'email': f'{username}@example.com'},
        )
        if created:
            user.set_password(PASSWORD)
            user.save()
        Profile.objects.get_or_create(user=user, defaults=profile)
        return user

    @transaction.atomic
    def handle(self, *args, **options):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', PASSWORD)

        tutor = self.make_user(
            'tutor',
            'Sara',
            'Nasser',
            role='tutor',
            is_approved=True,
            specialization='Web Development',
            hourly_rate=25,
            bio='Django developer and tutor.',
        )
        self.make_user(
            'pending_tutor',
            'Omar',
            'Saleh',
            role='tutor',
            specialization='Mathematics',
            hourly_rate=15,
        )
        student = self.make_user('student', 'Lina', 'Hasan', role='student')

        for title, category_name, level, price, _ in COURSES:
            category, _ = Category.objects.get_or_create(name=category_name)
            course, created = Course.objects.get_or_create(
                title=title,
                tutor=tutor,
                defaults={
                    'category': category,
                    'level': level,
                    'price': price,
                    'is_published': True,
                    'description': f'{title}: a practical course with short, clear lessons and examples.',
                },
            )
            if created:
                for order, name in enumerate(['Introduction', 'Core concepts', 'Practice'], start=1):
                    Lesson.objects.create(
                        course=course,
                        order=order,
                        title=name,
                        content=f'{name} of "{title}".\nRead the notes, then try the exercise yourself.',
                    )

        first_course = Course.objects.get(title=COURSES[0][0], tutor=tutor)
        enrollment, _ = Enrollment.objects.get_or_create(student=student, course=first_course)
        enrollment.completed_lessons.add(first_course.lessons.first())

        self.seed_sessions(tutor, student)
        self.stdout.write(self.style.SUCCESS(f'Demo data ready. Password for all accounts: {PASSWORD}'))

    def seed_sessions(self, tutor, student):
        today = timezone.localdate()

        if not Booking.objects.filter(student=student, status=Booking.Status.DONE).exists():
            past, _ = AvailabilitySlot.objects.get_or_create(
                tutor=tutor, date=today - timedelta(days=3), start_time=time(10), end_time=time(11)
            )
            booking = Booking.objects.create(student=student, slot=past, status=Booking.Status.DONE, note='Models help')
            Review.objects.create(booking=booking, rating=5, comment='Very clear explanation.')

        for days in (2, 3, 4):
            AvailabilitySlot.objects.get_or_create(
                tutor=tutor, date=today + timedelta(days=days), start_time=time(17), end_time=time(18)
            )
