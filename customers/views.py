from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from appointments.models import Appointment

from .models import CustomerProfile


@login_required
def customer_dashboard(request):
    profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
    appointments = (
        Appointment.objects.select_related("service", "staff_member__user")
        .filter(customer=profile)
        .order_by("-appointment_date", "-appointment_time")[:10]
    )
    upcoming_count = Appointment.objects.filter(
        customer=profile,
        status__in=[Appointment.Status.PENDING, Appointment.Status.CONFIRMED],
    ).count()

    return render(
        request,
        "customers/customer_dashboard.html",
        {
            "customer_profile": profile,
            "appointments": appointments,
            "upcoming_count": upcoming_count,
        },
    )
