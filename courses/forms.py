from django import forms

from accounts.forms import BootstrapFormMixin

from .models import Course, Lesson


class CourseForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Course
        fields = ('title', 'category', 'level', 'price', 'description', 'is_published')

    def clean_title(self):
        title = self.cleaned_data['title']
        if len(title) < 5:
            raise forms.ValidationError('The title must be at least 5 characters.')
        return title


class LessonForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ('title', 'order', 'content')

    def clean_order(self):
        order = self.cleaned_data['order']
        # "course" is not a form field, so check the unique order here.
        others = Lesson.objects.filter(course=self.instance.course, order=order).exclude(pk=self.instance.pk)
        if others.exists():
            raise forms.ValidationError('Another lesson in this course already has this order.')
        return order
