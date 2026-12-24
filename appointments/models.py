from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from customers.models import CustomerProfile
from services.models import Service
from staff.models import StaffProfile


class Appointment(models.Model):
    """Represents a client booking request for a StudioFlow service."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    customer = models.ForeignKey(
        CustomerProfile,
        on_delete=models.CASCADE,
        related_name="appointments",
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name="appointments",
    )
    staff_member = models.ForeignKey(
        StaffProfile,
        on_delete=models.SET_NULL,
        related_name="appointments",
        null=True,
        blank=True,
    )
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-appointment_date", "-appointment_time"]

    def clean(self):
        super().clean()
        if self.appointment_date and self.appointment_date < timezone.localdate():
            raise ValidationError({"appointment_date": "Appointment date cannot be in the past."})
        if self.service_id and not self.service.is_active:
            raise ValidationError({"service": "Selected service is currently unavailable."})

    def __str__(self) -> str:
        return f"{self.service.name} — {self.customer.display_name} ({self.appointment_date})"
