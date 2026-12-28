from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Extra data for a user. The admin role is Django's superuser."""

    class Role(models.TextChoices):
        STUDENT = 'student', 'Student'
        TUTOR = 'tutor', 'Tutor'

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)
    phone = models.CharField(max_length=20, blank=True)
    bio = models.TextField(blank=True)

    # Tutor fields (used when role = tutor)
    is_approved = models.BooleanField(default=False)
    specialization = models.CharField(max_length=100, blank=True)
    hourly_rate = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)

    last_activity = models.DateTimeField(null=True, blank=True, editable=False)

    def __str__(self):
        return f'{self.user.username} ({self.get_role_display()})'

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_tutor(self):
        return self.role == self.Role.TUTOR
