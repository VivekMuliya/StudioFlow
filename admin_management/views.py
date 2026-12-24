from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from accounts.models import User
from appointments.models import Appointment
from core.models import ContactInquiry
from customers.models import CustomerProfile
from services.models import Service, ServiceCategory
from staff.models import StaffProfile


@login_required
def dashboard(request):
    if not request.user.is_studio_admin:
        raise PermissionDenied("Only studio administrators may access this page.")

    stats = {
        "total_users": User.objects.count(),
        "total_customers": CustomerProfile.objects.count(),
        "total_staff": StaffProfile.objects.count(),
        "active_services": Service.objects.filter(is_active=True).count(),
        "total_categories": ServiceCategory.objects.count(),
        "pending_appointments": Appointment.objects.filter(status=Appointment.Status.PENDING).count(),
        "confirmed_appointments": Appointment.objects.filter(status=Appointment.Status.CONFIRMED).count(),
        "open_inquiries": ContactInquiry.objects.filter(is_resolved=False).count(),
    }

    recent_appointments = Appointment.objects.select_related(
        "service", "customer__user", "staff_member__user"
    )[:6]
    recent_inquiries = ContactInquiry.objects.all()[:5]

    return render(
        request,
        "admin_management/dashboard.html",
        {
            "stats": stats,
            "recent_appointments": recent_appointments,
            "recent_inquiries": recent_inquiries,
        },
    )
