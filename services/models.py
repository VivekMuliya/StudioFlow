from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class ServiceCategory(models.Model):
    """Groups studio services (e.g. Hair Studio, Skin & Facial, Nails, Wellness)."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name_plural = "Service categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def default_static_image(self) -> str:
        slug = (self.slug or "").lower()
        if "hair" in slug:
            return "images/service-haircut.jpg"
        if "skin" in slug or "facial" in slug:
            return "images/service-facial.jpg"
        if "nail" in slug or "spa" in slug:
            return "images/service-nails.jpg"
        return "images/hero-studio.jpg"

    def __str__(self) -> str:
        return self.name


class Service(models.Model):
    """Individual salon or wellness service offered by StudioFlow."""

    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.CASCADE,
        related_name="services",
    )
    name = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    description = models.TextField()
    duration_minutes = models.PositiveIntegerField(help_text="Duration in minutes")
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to="services/", blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["category__display_order", "name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)
            slug = base
            counter = 1
            while Service.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                counter += 1
                slug = f"{base}-{counter}"
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def default_static_image(self) -> str:
        key = f"{self.slug} {self.name}".lower()
        if any(word in key for word in ("balayage", "color", "colour", "repair", "keratin")):
            return "images/service-balayage.jpg"
        if any(word in key for word in ("hair", "cut", "blowout")):
            return "images/service-haircut.jpg"
        if any(word in key for word in ("facial", "hydraglow", "detox", "skin")):
            return "images/service-facial.jpg"
        if any(word in key for word in ("aromatherapy", "relief", "massage", "shoulder", "scalp")):
            return "images/service-spa.jpg"
        if any(word in key for word in ("manicure", "pedicure", "nail", "gel")):
            return "images/service-nails.jpg"
        return self.category.default_static_image

    def get_absolute_url(self):
        return reverse("services:detail", kwargs={"slug": self.slug})

    def __str__(self) -> str:
        return f"{self.name} ({self.duration_minutes} min)"
