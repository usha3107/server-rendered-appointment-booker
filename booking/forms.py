from django import forms
from .models import Appointment


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['subject', 'datetime']
        widgets = {
            'subject': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Enter appointment subject (e.g. Doctor Consultation)',
                'id': 'id_subject'
            }),
            'datetime': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-input',
                'id': 'id_datetime'
            }),
        }
        labels = {
            'subject': 'Appointment Subject',
            'datetime': 'Date and Time',
        }
