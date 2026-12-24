from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("service", "customer", "staff_member", "appointment_date", "appointment_time", "status")
    list_filter = ("status", "appointment_date", "service__category")
    search_fields = ("customer__user__username", "customer__user__first_name", "service__name")
    date_hierarchy = "appointment_date"
