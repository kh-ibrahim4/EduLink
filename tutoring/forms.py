from django import forms

from accounts.forms import BootstrapFormMixin

from .models import AvailabilitySlot, Review


class SlotForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = AvailabilitySlot
        fields = ('date', 'start_time', 'end_time')
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'start_time': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
            'end_time': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
        }


class BookingForm(BootstrapFormMixin, forms.Form):
    slot = forms.IntegerField(widget=forms.HiddenInput)
    note = forms.CharField(max_length=500, required=False, widget=forms.Textarea(attrs={'rows': 2}))


class ReviewForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Review
        fields = ('rating', 'comment')
        widgets = {
            'rating': forms.Select(choices=[(i, f'{i} / 5') for i in range(5, 0, -1)]),
            'comment': forms.Textarea(attrs={'rows': 4}),
        }
