from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name


class CourseQuerySet(models.QuerySet):
    def visible(self):
        """Published courses of approved tutors (BR-1)."""
        return self.filter(is_published=True, tutor__profile__is_approved=True)


class Course(models.Model):
    class Level(models.TextChoices):
        BEGINNER = 'beginner', 'Beginner'
        INTERMEDIATE = 'intermediate', 'Intermediate'
        ADVANCED = 'advanced', 'Advanced'

    tutor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='courses',
        limit_choices_to={'profile__role': 'tutor'},
    )
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='courses')
    title = models.CharField(max_length=200)
    description = models.TextField()
    level = models.CharField(max_length=20, choices=Level.choices, default=Level.BEGINNER)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    is_published = models.BooleanField(default=False)
    students = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through='Enrollment', related_name='enrolled_courses', blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = CourseQuerySet.as_manager()

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return self.title


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    content = models.TextField()
    order = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])

    class Meta:
        ordering = ['order', 'id']
        constraints = [
            models.UniqueConstraint(fields=['course', 'order'], name='unique_lesson_order_per_course'),
        ]

    def __str__(self):
        return f'{self.order}. {self.title}'


class Enrollment(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments',
        limit_choices_to={'profile__role': 'student'},
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    completed_lessons = models.ManyToManyField(Lesson, blank=True, related_name='completed_by')
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-enrolled_at']
        constraints = [
            # BR-2: a student cannot enroll in the same course twice.
            models.UniqueConstraint(fields=['student', 'course'], name='unique_enrollment'),
        ]

    def __str__(self):
        return f'{self.student} -> {self.course}'

    @property
    def progress(self):
        """BR-3: completed lessons / total lessons x 100."""
        total = self.course.lessons.count()
        if total == 0:
            return 0
        completed = self.completed_lessons.filter(course=self.course).count()
        return round(completed / total * 100)
