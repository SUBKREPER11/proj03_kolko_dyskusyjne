from django import forms

from .models import Event


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ('kind', 'description')
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}
