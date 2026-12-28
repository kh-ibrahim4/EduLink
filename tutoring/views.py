from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import student_required, tutor_required

from .forms import BookingForm, ReviewForm, SlotForm
from .models import AvailabilitySlot, Booking, Review


def approved_tutors():
    """BR-1: only approved tutors are shown."""
    return User.objects.filter(profile__role='tutor', profile__is_approved=True).select_related('profile')


def tutor_list(request):
    query = request.GET.get('q', '').strip()
    tutors = approved_tutors().annotate(avg_rating=Avg('slots__bookings__review__rating'))
    if query:
        tutors = tutors.filter(
            Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(profile__specialization__icontains=query)
        )
    page = Paginator(tutors.order_by('first_name', 'id'), 9).get_page(request.GET.get('page'))
    return render(request, 'tutoring/tutor_list.html', {'page': page, 'query': query})


def tutor_detail(request, pk):
    tutor = get_object_or_404(approved_tutors(), pk=pk)
    reviews = Review.objects.filter(booking__slot__tutor=tutor).select_related('booking__student')

    now = timezone.localtime()
    upcoming = tutor.slots.filter(Q(date__gt=now.date()) | Q(date=now.date(), start_time__gt=now.time()))
    free_slots = upcoming.exclude(
        bookings__status__in=[Booking.Status.PENDING, Booking.Status.CONFIRMED, Booking.Status.DONE]
    )

    context = {
        'tutor': tutor,
        'slots': free_slots,
        'reviews': reviews,
        'avg_rating': reviews.aggregate(avg=Avg('rating'))['avg'],
        'courses': tutor.courses.visible(),
    }
    return render(request, 'tutoring/tutor_detail.html', context)


@require_POST
@student_required
def book(request, pk):
    tutor = get_object_or_404(approved_tutors(), pk=pk)
    form = BookingForm(request.POST)
    if form.is_valid():
        slot = get_object_or_404(AvailabilitySlot, pk=form.cleaned_data['slot'], tutor=tutor)
        try:
            Booking.book(request.user, slot.pk, form.cleaned_data['note'])
        except ValidationError as error:
            messages.error(request, error.messages[0])
        else:
            messages.success(request, 'Booking sent. Wait for the tutor to confirm it.')
            return redirect('tutoring:my_bookings')
    else:
        messages.error(request, 'Please check your note and try again.')
    return redirect('tutoring:tutor_detail', pk=pk)


def add_actions(bookings, user):
    for booking in bookings:
        booking.actions = booking.allowed_actions(user)
    return bookings


@student_required
def my_bookings(request):
    bookings = request.user.bookings.select_related('slot__tutor', 'review')
    return render(request, 'tutoring/my_bookings.html', {'bookings': add_actions(bookings, request.user)})


@tutor_required
def tutor_bookings(request):
    bookings = Booking.objects.filter(slot__tutor=request.user).select_related('slot', 'student', 'review')
    return render(request, 'tutoring/tutor_bookings.html', {'bookings': add_actions(bookings, request.user)})


@require_POST
@login_required
def change_status(request, pk):
    # Only the booking's student or tutor can reach it (BR-10).
    booking = get_object_or_404(
        Booking.objects.select_related('slot'),
        Q(student=request.user) | Q(slot__tutor=request.user),
        pk=pk,
    )
    try:
        booking.change_status(request.POST.get('status', ''), request.user)
    except ValidationError as error:
        messages.error(request, error.messages[0])
    else:
        messages.success(request, f'Booking is now {booking.get_status_display().lower()}.')

    if booking.student == request.user:
        return redirect('tutoring:my_bookings')
    return redirect('tutoring:tutor_bookings')


@student_required
def review_create(request, booking_pk):
    booking = get_object_or_404(Booking, pk=booking_pk, student=request.user)
    if not booking.can_be_reviewed:  # BR-8
        messages.error(request, 'You can review a session once, after it is done.')
        return redirect('tutoring:my_bookings')

    form = ReviewForm(request.POST or None, instance=Review(booking=booking))
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Thank you for your review.')
        return redirect('tutoring:my_bookings')
    return render(request, 'tutoring/review_form.html', {'form': form, 'booking': booking})


# ---------- Tutor pages ----------

@tutor_required
def dashboard(request):
    bookings = Booking.objects.filter(slot__tutor=request.user)
    counts = dict(bookings.order_by().values_list('status').annotate(total=Count('id')))
    context = {
        'course_count': request.user.courses.count(),
        'booking_count': bookings.count(),
        'avg_rating': Review.objects.filter(booking__slot__tutor=request.user).aggregate(avg=Avg('rating'))['avg'],
        'status_counts': [(label, counts.get(value, 0)) for value, label in Booking.Status.choices],
    }
    return render(request, 'tutoring/dashboard.html', context)


@tutor_required
def slot_list(request):
    """Show the tutor's time slots and add a new one."""
    form = SlotForm(request.POST or None, instance=AvailabilitySlot(tutor=request.user))
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Time slot added.')
        return redirect('tutoring:slot_list')
    context = {'form': form, 'slots': request.user.slots.all()}
    return render(request, 'tutoring/slot_list.html', context)


@tutor_required
def slot_edit(request, pk):
    slot = get_object_or_404(AvailabilitySlot, pk=pk, tutor=request.user)
    if slot.is_booked:
        messages.error(request, 'A booked time slot cannot be changed.')
        return redirect('tutoring:slot_list')

    form = SlotForm(request.POST or None, instance=slot)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Time slot updated.')
        return redirect('tutoring:slot_list')
    return render(request, 'courses/form.html', {'form': form, 'title': 'Edit time slot'})


@tutor_required
def slot_delete(request, pk):
    slot = get_object_or_404(AvailabilitySlot, pk=pk, tutor=request.user)
    if slot.bookings.exists():
        messages.error(request, 'This time slot has bookings, so it cannot be deleted.')
        return redirect('tutoring:slot_list')
    if request.method == 'POST':
        slot.delete()
        messages.success(request, 'Time slot deleted.')
        return redirect('tutoring:slot_list')
    return render(request, 'confirm_delete.html', {'object': slot})
