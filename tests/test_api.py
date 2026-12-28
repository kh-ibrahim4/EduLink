from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from courses.models import Course
from tutoring.models import Booking

from .base import PASSWORD, BaseTestCase


class ApiTests(BaseTestCase, APITestCase):
    def test_course_list_shows_published_only(self):
        self.make_course(self.tutor, 'Draft course', published=False)
        self.make_course(self.pending_tutor, 'Pending course')
        response = self.client.get(reverse('api:course_list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([c['title'] for c in response.data['results']], ['Django Basics'])

    def test_course_detail_has_lessons_without_content(self):
        response = self.client.get(reverse('api:course_detail', args=[self.course.pk]))
        self.assertEqual(len(response.data['lessons']), 2)
        self.assertNotIn('content', response.data['lessons'][0])

    def test_hidden_course_is_404(self):
        draft = Course.objects.create(
            tutor=self.tutor, category=self.category, title='Draft', description='d'
        )
        response = self.client.get(reverse('api:course_detail', args=[draft.pk]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_bookings_only_for_students(self):
        url = reverse('api:booking_list')
        self.assertEqual(self.client.get(url).status_code, status.HTTP_403_FORBIDDEN)
        self.client.force_authenticate(self.tutor)
        response = self.client.post(url, {'slot': self.slot.pk})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_and_list_own_bookings(self):
        url = reverse('api:booking_list')
        self.client.force_authenticate(self.student)
        response = self.client.post(url, {'slot': self.slot.pk, 'note': 'ORM', 'status': 'done'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'pending')

        response = self.client.post(url, {'slot': self.slot.pk})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.client.force_authenticate(self.other_student)
        self.assertEqual(self.client.get(url).data['count'], 0)
        self.assertEqual(Booking.objects.count(), 1)

    def test_bad_slots_are_rejected(self):
        self.client.force_authenticate(self.student)
        past = self.make_slot(self.tutor, days=-1)
        pending = self.make_slot(self.pending_tutor)
        for slot_id in (past.pk, pending.pk, 999999):
            response = self.client.post(reverse('api:booking_list'), {'slot': slot_id})
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST, slot_id)

    def test_token_authentication(self):
        response = self.client.post(reverse('api:token'), {'username': 'student', 'password': PASSWORD})
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {response.data['token']}")
        response = self.client.get(reverse('api:booking_list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
