from django.contrib import admin

from .models import Category, Course, Enrollment, Lesson


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'tutor', 'category', 'level', 'price', 'is_published', 'created_at')
    list_filter = ('is_published', 'level', 'category')
    search_fields = ('title', 'description', 'tutor__username')
    list_select_related = ('tutor', 'category')
    inlines = [LessonInline]


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'progress_percent', 'enrolled_at')
    list_filter = ('course',)
    search_fields = ('student__username', 'course__title')
    filter_horizontal = ('completed_lessons',)

    @admin.display(description='Progress')
    def progress_percent(self, obj):
        return f'{obj.progress}%'
