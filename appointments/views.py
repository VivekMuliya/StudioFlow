from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from customers.models import CustomerProfile
from services.models import Service

from .forms import AppointmentRequestForm
from .models import Appointment


@login_required
def appointment_list(request):
    user = request.user
    if user.is_studio_admin:
        appointments = Appointment.objects.select_related(
            "service", "customer__user", "staff_member__user"
        )
        scope_label = "All studio appointments"
    elif user.is_staff_member and hasattr(user, "staff_profile"):
        appointments = Appointment.objects.select_related(
            "service", "customer__user", "staff_member__user"
        ).filter(staff_member=user.staff_profile)
        scope_label = "Your assigned appointments"
    else:
        customer_profile, _ = CustomerProfile.objects.get_or_create(user=user)
        appointments = Appointment.objects.select_related(
            "service", "customer__user", "staff_member__user"
        ).filter(customer=customer_profile)
        scope_label = "Your appointment requests"

    return render(
        request,
        "appointments/appointment_list.html",
        {
            "appointments": appointments,
            "scope_label": scope_label,
        },
    )


@login_required
def appointment_book(request):
    initial = {}
    service_slug = request.GET.get("service", "").strip()
    if service_slug:
        selected = Service.objects.filter(slug=service_slug, is_active=True).first()
        if selected:
            initial["service"] = selected

    if request.method == "POST":
        form = AppointmentRequestForm(request.POST)
        if form.is_valid():
            customer_profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
            appointment = form.save(commit=False)
            appointment.customer = customer_profile
            appointment.status = Appointment.Status.PENDING
            appointment.save()
            messages.success(
                request,
                f"Appointment request for {appointment.service.name} submitted for {appointment.appointment_date}.",
            )
            return redirect("appointments:list")
        messages.error(request, "Please correct the highlighted fields to submit your booking request.")
    else:
        form = AppointmentRequestForm(initial=initial)

    return render(request, "appointments/appointment_book.html", {"form": form})
