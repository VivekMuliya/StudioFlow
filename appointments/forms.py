from django import forms
from django.utils import timezone

from services.models import Service
from staff.models import StaffProfile

from .models import Appointment


class AppointmentRequestForm(forms.ModelForm):
    """Form for logged-in users to request a studio appointment."""

    class Meta:
        model = Appointment
        fields = ("service", "staff_member", "appointment_date", "appointment_time", "notes")
        widgets = {
            "appointment_date": forms.DateInput(attrs={"type": "date"}),
            "appointment_time": forms.TimeInput(attrs={"type": "time"}),
            "notes": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Any styling preferences, allergies, or timing notes...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].queryset = Service.objects.filter(is_active=True).select_related("category")
        self.fields["staff_member"].queryset = StaffProfile.objects.filter(is_available=True).select_related("user")
        self.fields["staff_member"].required = False
        self.fields["staff_member"].empty_label = "No preference (first available specialist)"

    def clean_appointment_date(self):
        date = self.cleaned_data["appointment_date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Please choose today or a future date.")
        return date
