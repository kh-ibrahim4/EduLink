from django.core.exceptions import ValidationError
from rest_framework import serializers

from courses.models import Course, Lesson
from tutoring.models import AvailabilitySlot, Booking


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        # The lesson content is only for enrolled students, so it is not here.
        fields = ['id', 'title', 'order']


class CourseSerializer(serializers.ModelSerializer):
    category = serializers.CharField(source='category.name', read_only=True)
    tutor = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'level', 'price', 'category', 'tutor', 'created_at']

    def get_tutor(self, obj) -> str:
        return obj.tutor.get_full_name() or obj.tutor.username


class CourseDetailSerializer(CourseSerializer):
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta(CourseSerializer.Meta):
        fields = CourseSerializer.Meta.fields + ['lessons']


class BookingSerializer(serializers.ModelSerializer):
    slot = serializers.PrimaryKeyRelatedField(queryset=AvailabilitySlot.objects.all())
    tutor = serializers.CharField(source='slot.tutor.username', read_only=True)
    date = serializers.DateField(source='slot.date', read_only=True)
    start_time = serializers.TimeField(source='slot.start_time', read_only=True)
    end_time = serializers.TimeField(source='slot.end_time', read_only=True)
    note = serializers.CharField(max_length=500, required=False, allow_blank=True)

    class Meta:
        model = Booking
        fields = ['id', 'slot', 'tutor', 'date', 'start_time', 'end_time', 'status', 'note', 'created_at']
        read_only_fields = ['status', 'created_at']

    def create(self, validated_data):
        # The same business rules as the website (BR-1, BR-6).
        try:
            return Booking.book(
                student=self.context['request'].user,
                slot_id=validated_data['slot'].pk,
                note=validated_data.get('note', ''),
            )
        except ValidationError as error:
            raise serializers.ValidationError({'slot': error.messages})
