
from django import forms
from .models import Event


class EventForm(forms.ModelForm):

    class Meta:
        model = Event

        fields = [
            'title',
            'description',
            'event_type',
            'event_date',
            'registration_deadline',
            'venue',
            'status',
            'max_participants',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter event title'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter event description'
            }),

            'event_type': forms.Select(attrs={
                'class': 'form-control'
            }),

            'event_date': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-control'
            }),

            'registration_deadline': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-control'
            }),

            'venue': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter event venue'
            }),

            'status': forms.Select(attrs={
                'class': 'form-control'
            }),

            'max_participants': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Maximum participants'
            }),
        }
