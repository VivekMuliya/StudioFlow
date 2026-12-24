from django.db import models


class ContactInquiry(models.Model):
    """Stores contact messages submitted through the public Contact page."""

    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Contact inquiries"

    def __str__(self) -> str:
        return f"{self.subject} — {self.name}"
