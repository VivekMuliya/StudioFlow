from django.db import models


class ContactInquiry(models.Model):
    """Stores contact messages submitted through the public Contact page."""

    class Topic(models.TextChoices):
        GENERAL = "general", "General Question"
        BOOKING = "booking", "Booking Assistance"
        SERVICES = "services", "Service Guidance"
        GROUP = "group", "Bridal / Group Inquiry"
        FEEDBACK = "feedback", "Feedback"

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    topic = models.CharField(max_length=20, choices=Topic.choices, default=Topic.GENERAL)
    subject = models.CharField(max_length=150)
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Contact inquiries"

    def __str__(self) -> str:
        return f"[{self.get_topic_display()}] {self.subject} — {self.name}"
