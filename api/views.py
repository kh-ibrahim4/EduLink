from rest_framework import generics

from courses.models import Course
from tutoring.models import Booking

from .permissions import IsStudent
from .serializers import BookingSerializer, CourseDetailSerializer, CourseSerializer


class CourseList(generics.ListAPIView):
    serializer_class = CourseSerializer

    def get_queryset(self):
        return Course.objects.visible().select_related('category', 'tutor')


class CourseDetail(generics.RetrieveAPIView):
    serializer_class = CourseDetailSerializer

    def get_queryset(self):
        return Course.objects.visible().select_related('category', 'tutor').prefetch_related('lessons')


class BookingList(generics.ListCreateAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        return Booking.objects.filter(student=self.request.user).select_related('slot__tutor')
