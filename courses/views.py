from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import student_required, tutor_required
from tutoring.models import Review
from tutoring.views import approved_tutors

from . import favorites
from .forms import CourseForm, LessonForm
from .models import Category, Course, Enrollment, Lesson


def is_student(user):
    profile = getattr(user, 'profile', None)
    return bool(profile and profile.is_student)


def home(request):
    courses = Course.objects.visible().select_related('category', 'tutor')[:3]
    visible = Course.objects.visible()
    published = Q(courses__is_published=True, courses__tutor__profile__is_approved=True)
    context = {
        'courses': courses,
        'course_count': visible.count(),
        'lesson_count': Lesson.objects.filter(course__in=visible).count(),
        'tutor_count': approved_tutors().count(),
        'tutors': approved_tutors().annotate(avg_rating=Avg('slots__bookings__review__rating')).order_by('id')[:3],
        'categories': Category.objects.annotate(total=Count('courses', filter=published)).filter(total__gt=0),
    }
    return render(request, 'courses/home.html', context)


def course_list(request):
    courses = Course.objects.visible().select_related('category', 'tutor')

    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')
    level = request.GET.get('level', '')
    if query:
        courses = courses.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category_id.isdigit():
        courses = courses.filter(category_id=category_id)
    if level in Course.Level.values:
        courses = courses.filter(level=level)

    page = Paginator(courses, 6).get_page(request.GET.get('page'))

    params = request.GET.copy()
    params.pop('page', None)

    context = {
        'page': page,
        'categories': Category.objects.all(),
        'levels': Course.Level.choices,
        'query': query,
        'category_id': category_id,
        'level': level,
        'params': params.urlencode(),
    }
    return render(request, 'courses/course_list.html', context)


def course_detail(request, pk):
    course = get_object_or_404(Course.objects.select_related('category', 'tutor__profile'), pk=pk)
    enrollment = None
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(course=course, student=request.user).first()

    is_owner = request.user == course.tutor
    is_visible = Course.objects.visible().filter(pk=course.pk).exists()
    if not (is_visible or is_owner or enrollment):
        raise Http404('Course not found.')

    rating = Review.objects.filter(booking__slot__tutor=course.tutor).aggregate(avg=Avg('rating'))['avg']
    context = {
        'course': course,
        'lessons': course.lessons.all(),
        'enrollment': enrollment,
        'completed_ids': set(enrollment.completed_lessons.values_list('id', flat=True)) if enrollment else set(),
        'is_owner': is_owner,
        'is_favorite': course.pk in favorites.get_ids(request),
        'tutor_rating': rating,
        'can_enroll': not request.user.is_authenticated or is_student(request.user),
    }
    return render(request, 'courses/course_detail.html', context)


@require_POST
@student_required
def enroll(request, pk):
    course = get_object_or_404(Course.objects.visible(), pk=pk)
    _, created = Enrollment.objects.get_or_create(course=course, student=request.user)
    if created:
        messages.success(request, f'You are now enrolled in "{course.title}".')
    else:
        messages.error(request, 'You are already enrolled in this course.')
    return redirect('courses:course_detail', pk=pk)


@require_POST
@student_required
def toggle_favorite(request, pk):
    course = get_object_or_404(Course.objects.visible(), pk=pk)
    if favorites.toggle(request, course.pk):
        messages.success(request, 'Added to your favorites.')
    else:
        messages.info(request, 'Removed from your favorites.')
    return redirect('courses:course_detail', pk=pk)


@student_required
def favorite_list(request):
    courses = Course.objects.visible().filter(pk__in=favorites.get_ids(request))
    return render(request, 'courses/favorites.html', {'courses': courses.select_related('category', 'tutor')})


@student_required
def my_courses(request):
    enrollments = request.user.enrollments.select_related('course__category', 'course__tutor')
    return render(request, 'courses/my_courses.html', {'enrollments': enrollments})


def get_lesson_for_user(request, pk):
    lesson = get_object_or_404(Lesson.objects.select_related('course__tutor'), pk=pk)
    enrollment = Enrollment.objects.filter(course=lesson.course, student=request.user).first()
    return lesson, enrollment


def lesson_detail(request, pk):
    if not request.user.is_authenticated:
        return redirect(f'/accounts/login/?next={request.path}')

    lesson, enrollment = get_lesson_for_user(request, pk)
    if enrollment is None and lesson.course.tutor != request.user:
        messages.error(request, 'Enroll in the course to open its lessons.')
        return redirect('courses:course_detail', pk=lesson.course_id)

    lessons = list(lesson.course.lessons.all())
    index = lessons.index(lesson)
    context = {
        'lesson': lesson,
        'enrollment': enrollment,
        'is_completed': bool(enrollment) and enrollment.completed_lessons.filter(pk=pk).exists(),
        'previous_lesson': lessons[index - 1] if index > 0 else None,
        'next_lesson': lessons[index + 1] if index + 1 < len(lessons) else None,
    }
    return render(request, 'courses/lesson_detail.html', context)


@require_POST
@student_required
def toggle_lesson(request, pk):
    lesson, enrollment = get_lesson_for_user(request, pk)
    if enrollment is None:
        messages.error(request, 'Enroll in the course first.')
        return redirect('courses:course_detail', pk=lesson.course_id)

    if enrollment.completed_lessons.filter(pk=pk).exists():
        enrollment.completed_lessons.remove(lesson)
        messages.info(request, 'Lesson marked as not completed.')
    else:
        enrollment.completed_lessons.add(lesson)
        messages.success(request, 'Lesson completed. Well done!')
    return redirect('courses:lesson_detail', pk=pk)


@tutor_required
def tutor_courses(request):
    courses = request.user.courses.select_related('category').annotate(
        lesson_count=Count('lessons', distinct=True),
        student_count=Count('enrollments', distinct=True),
    )
    return render(request, 'courses/tutor_courses.html', {'courses': courses})


@tutor_required
def course_create(request):
    form = CourseForm(request.POST or None, instance=Course(tutor=request.user))
    if request.method == 'POST' and form.is_valid():
        course = form.save()
        messages.success(request, 'Course created. Now add its lessons.')
        return redirect('courses:course_detail', pk=course.pk)
    return render(request, 'courses/form.html', {'form': form, 'title': 'New course'})


@tutor_required
def course_edit(request, pk):
    course = get_object_or_404(Course, pk=pk, tutor=request.user)
    form = CourseForm(request.POST or None, instance=course)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Course updated.')
        return redirect('courses:course_detail', pk=course.pk)
    return render(request, 'courses/form.html', {'form': form, 'title': 'Edit course'})


@tutor_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk, tutor=request.user)
    if request.method == 'POST':
        course.delete()
        messages.success(request, 'Course deleted.')
        return redirect('courses:tutor_courses')
    return render(request, 'confirm_delete.html', {'object': course})


@tutor_required
def lesson_create(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk, tutor=request.user)
    lesson = Lesson(course=course, order=course.lessons.count() + 1)
    form = LessonForm(request.POST or None, instance=lesson)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Lesson added.')
        return redirect('courses:course_detail', pk=course.pk)
    return render(request, 'courses/form.html', {'form': form, 'title': f'New lesson in {course.title}'})


@tutor_required
def lesson_edit(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk, course__tutor=request.user)
    form = LessonForm(request.POST or None, instance=lesson)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Lesson updated.')
        return redirect('courses:course_detail', pk=lesson.course_id)
    return render(request, 'courses/form.html', {'form': form, 'title': 'Edit lesson'})


@tutor_required
def lesson_delete(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk, course__tutor=request.user)
    if request.method == 'POST':
        course_pk = lesson.course_id
        lesson.delete()
        messages.success(request, 'Lesson deleted.')
        return redirect('courses:course_detail', pk=course_pk)
    return render(request, 'confirm_delete.html', {'object': lesson})
