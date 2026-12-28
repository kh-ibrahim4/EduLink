from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.db import transaction

from .models import Profile


class BootstrapFormMixin:
    """Add Bootstrap CSS classes to every field of a form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs['class'] = 'form-check-input'
            elif isinstance(widget, forms.Select):
                widget.attrs['class'] = 'form-select'
            else:
                widget.attrs['class'] = 'form-control'


def check_tutor_fields(form, data):
    """A tutor must have a specialization and a positive hourly rate."""
    if not data.get('specialization'):
        form.add_error('specialization', 'Tutors must enter a specialization.')
    rate = data.get('hourly_rate')
    if rate is None or rate <= 0:
        form.add_error('hourly_rate', 'Tutors must enter an hourly rate greater than zero.')


class RegisterForm(BootstrapFormMixin, UserCreationForm):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    role = forms.ChoiceField(choices=Profile.Role.choices)
    specialization = forms.CharField(max_length=100, required=False, help_text='Tutors only.')
    hourly_rate = forms.DecimalField(max_digits=7, decimal_places=2, required=False, help_text='Tutors only.')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email

    def clean(self):
        data = super().clean()
        if data.get('role') == Profile.Role.TUTOR:
            check_tutor_fields(self, data)
        return data

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=True)
        is_tutor = self.cleaned_data['role'] == Profile.Role.TUTOR
        # A new tutor is always unapproved (BR-1).
        Profile.objects.create(
            user=user,
            role=self.cleaned_data['role'],
            specialization=self.cleaned_data['specialization'] if is_tutor else '',
            hourly_rate=self.cleaned_data['hourly_rate'] if is_tutor else None,
        )
        return user


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    pass


class UserForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')

    def clean_email(self):
        email = self.cleaned_data['email']
        if email and User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('This email is already registered.')
        return email


class ProfileForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('phone', 'bio', 'specialization', 'hourly_rate')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.is_tutor:
            del self.fields['specialization']
            del self.fields['hourly_rate']

    def clean(self):
        data = super().clean()
        if self.instance.is_tutor:
            check_tutor_fields(self, data)
        return data
