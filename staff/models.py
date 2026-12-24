from django.conf import settings
from django.db import models
from django.urls import reverse


class StaffProfile(models.Model):
    """Studio specialist profile linked to an account."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="staff_profile",
    )
    title = models.CharField(max_length=100, default="Senior Specialist")
    specialty = models.CharField(max_length=150)
    bio = models.TextField(blank=True)
    experience_years = models.PositiveIntegerField(default=1)
    working_days = models.CharField(max_length=120, default="Tue – Sun")
    photo = models.ImageField(upload_to="staff/", blank=True, null=True)
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ["user__first_name", "user__username"]
        verbose_name = "Staff profile"
        verbose_name_plural = "Staff profiles"

    @property
    def display_name(self) -> str:
        return self.user.get_full_name() or self.user.username

    def get_absolute_url(self):
        return reverse("staff:detail", kwargs={"pk": self.pk})

    def __str__(self) -> str:
        return f"{self.display_name} — {self.title}"
