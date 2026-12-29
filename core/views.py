from django.contrib import messages
from django.shortcuts import redirect, render

from services.models import Service, ServiceCategory
from staff.models import StaffProfile

from .forms import ContactInquiryForm


STUDIO_HIGHLIGHTS = [
    {
        "tag": "Craft",
        "title": "Curated Rituals",
        "description": "Botanical, skin-barrier-friendly formulas and unhurried techniques designed around comfort.",
    },
    {
        "tag": "Team",
        "title": "Experienced Specialists",
        "description": "Dedicated stylists, skin therapists, and nail curators with focused studio specialties.",
    },
    {
        "tag": "Clarity",
        "title": "Transparent Pricing",
        "description": "Clear service durations and rates upfront so you can plan your visit without surprises.",
    },
    {
        "tag": "Ease",
        "title": "Simple Booking Requests",
        "description": "Pick your preferred service and specialist online, then track your visit in your portal.",
    },
]


def home(request):
    featured_services = (
        Service.objects.select_related("category")
        .filter(is_active=True, is_featured=True)
        .order_by("category__display_order", "name")[:6]
    )
    categories = ServiceCategory.objects.order_by("display_order", "name")
    team_members = StaffProfile.objects.select_related("user").filter(is_available=True)[:3]
    return render(
        request,
        "core/home.html",
        {
            "featured_services": featured_services,
            "categories": categories,
            "team_members": team_members,
            "highlights": STUDIO_HIGHLIGHTS,
        },
    )


def about(request):
    roles = [
        {
            "title": "Customer",
            "description": "Browse services, explore specialists, manage profile details, and request or track appointments.",
        },
        {
            "title": "Staff Specialist",
            "description": "Maintain studio bio and availability, and view assigned client appointments in one place.",
        },
        {
            "title": "Studio Admin",
            "description": "Oversee services, staff rosters, customer records, bookings, and incoming client inquiries.",
        },
    ]
    return render(
        request,
        "core/about.html",
        {
            "roles": roles,
            "highlights": STUDIO_HIGHLIGHTS,
            "service_count": Service.objects.filter(is_active=True).count(),
            "staff_count": StaffProfile.objects.filter(is_available=True).count(),
            "category_count": ServiceCategory.objects.count(),
        },
    )


def contact(request):
    if request.method == "POST":
        form = ContactInquiryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Thank you for reaching out! Our studio desk has received your inquiry.",
            )
            return redirect("core:contact")
        messages.error(request, "Please review the highlighted fields and try again.")
    else:
        form = ContactInquiryForm()
    return render(request, "core/contact.html", {"form": form})


def error_403(request, exception=None):
    return render(request, "errors/403.html", status=403)


def error_404(request, exception=None):
    return render(request, "errors/404.html", status=404)
