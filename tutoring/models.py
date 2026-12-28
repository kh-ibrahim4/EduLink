from datetime import datetime

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction
from django.utils import timezone


def is_approved_tutor(user):
    profile = getattr(user, 'profile', None)
    return bool(profile and profile.is_tutor and profile.is_approved)


class AvailabilitySlot(models.Model):
    tutor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='slots',
        limit_choices_to={'profile__role': 'tutor'},
    )
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        ordering = ['date', 'start_time']

    def __str__(self):
        return f'{self.tutor} | {self.date} {self.start_time:%H:%M}-{self.end_time:%H:%M}'

    @property
    def starts_at(self):
        return timezone.make_aware(datetime.combine(self.date, self.start_time))

    @property
    def ends_at(self):
        return timezone.make_aware(datetime.combine(self.date, self.end_time))

    @property
    def has_started(self):
        return self.starts_at <= timezone.now()

    @property
    def is_booked(self):
        return self.bookings.exclude(status=Booking.Status.CANCELLED).exists()

    def clean(self):
        if not (self.date and self.start_time and self.end_time):
            return
        if self.end_time <= self.start_time:
            raise ValidationError('End time must be after start time.')
        if self.has_started:
            raise ValidationError('A time slot cannot be in the past.')
        if self.tutor_id:
            overlapping = AvailabilitySlot.objects.filter(
                tutor_id=self.tutor_id,
                date=self.date,
                start_time__lt=self.end_time,
                end_time__gt=self.start_time,
            ).exclude(pk=self.pk)
            if overlapping.exists():
                raise ValidationError('This time overlaps with another of your time slots.')


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        CANCELLED = 'cancelled', 'Cancelled'
        DONE = 'done', 'Done'

    TRANSITIONS = {
        Status.PENDING: (Status.CONFIRMED, Status.CANCELLED),
        Status.CONFIRMED: (Status.DONE, Status.CANCELLED),
        Status.CANCELLED: (),
        Status.DONE: (),
    }

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
        limit_choices_to={'profile__role': 'student'},
    )
    slot = models.ForeignKey(AvailabilitySlot, on_delete=models.PROTECT, related_name='bookings')
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f'#{self.pk} {self.student} - {self.slot} ({self.status})'

    def clean(self):
        if self.pk:
            old = Booking.objects.get(pk=self.pk)
            if old.status != self.status:
                self.check_transition(old.status, self.status)
        if self.slot_id and self.status != self.Status.CANCELLED:
            others = Booking.objects.filter(slot_id=self.slot_id).exclude(status=self.Status.CANCELLED)
            if others.exclude(pk=self.pk).exists():
                raise ValidationError('This time slot is already booked.')

    @classmethod
    def check_transition(cls, old_status, new_status):
        if new_status not in cls.TRANSITIONS[old_status]:
            raise ValidationError(f'A booking cannot change from "{old_status}" to "{new_status}".')

    @classmethod
    @transaction.atomic
    def book(cls, student, slot_id, note=''):
        profile = getattr(student, 'profile', None)
        if not (profile and profile.is_student):
            raise ValidationError('Only students can book sessions.')

        slot = AvailabilitySlot.objects.select_for_update().get(pk=slot_id)
        if not is_approved_tutor(slot.tutor):
            raise ValidationError('This tutor is not available for booking.')
        if slot.has_started:
            raise ValidationError('This time has already started or ended.')
        if slot.is_booked:
            raise ValidationError('This time slot is already booked.')
        return cls.objects.create(student=student, slot=slot, note=note)

    def allowed_actions(self, user):
        is_tutor = user.pk == self.slot.tutor_id
        is_student = user.pk == self.student_id
        if not (is_tutor or is_student):
            return []

        allowed = []
        for new_status in self.TRANSITIONS[self.status]:
            can_confirm = new_status == self.Status.CONFIRMED and is_tutor
            can_finish = new_status == self.Status.DONE and is_tutor and self.slot.ends_at <= timezone.now()
            can_cancel = new_status == self.Status.CANCELLED and (
                self.status == self.Status.PENDING or not self.slot.has_started
            )
            if can_confirm or can_finish or can_cancel:
                allowed.append(new_status)
        return allowed

    def change_status(self, new_status, user):
        if new_status not in self.Status.values:
            raise ValidationError('Unknown booking status.')
        self.check_transition(self.status, new_status)
        if new_status not in self.allowed_actions(user):
            if new_status == self.Status.DONE:
                raise ValidationError('Only the tutor can mark a session as done, after it ends.')
            if new_status == self.Status.CONFIRMED:
                raise ValidationError('Only the tutor can confirm a booking.')
            raise ValidationError('You can no longer cancel this booking.')
        self.status = new_status
        self.save(update_fields=['status'])

    @property
    def can_be_reviewed(self):
        return self.status == self.Status.DONE and not hasattr(self, 'review')


class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='review')
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.rating}/5 for booking #{self.booking_id}'

    def clean(self):
        if self.booking_id and self.booking.status != Booking.Status.DONE:
            raise ValidationError('You can only review a session that is done.')
