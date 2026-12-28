from rest_framework import generics

from courses.models import Course
from tutoring.models import Booking

from .permissions import IsStudent
from .serializers import BookingSerializer, CourseDetailSerializer, CourseSerializer


class CourseList(generics.ListAPIView):
    """GET /api/courses/ - published courses (public)."""

    serializer_class = CourseSerializer

    def get_queryset(self):
        return Course.objects.visible().select_related('category', 'tutor')


class CourseDetail(generics.RetrieveAPIView):
    """GET /api/courses/{id}/ - one course with its lessons (public)."""

    serializer_class = CourseDetailSerializer

    def get_queryset(self):
        return Course.objects.visible().select_related('category', 'tutor').prefetch_related('lessons')


class BookingList(generics.ListCreateAPIView):
    """GET / POST /api/bookings/ - the current student's bookings."""

    serializer_class = BookingSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        # BR-10: a student sees only their own bookings.
        return Booking.objects.filter(student=self.request.user).select_related('slot__tutor')
