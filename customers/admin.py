from django.contrib import admin

from .models import CustomerProfile


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ("display_name", "preferred_contact", "loyalty_points", "created_at")
    list_filter = ("preferred_contact",)
    search_fields = ("user__username", "user__first_name", "user__last_name", "user__email")
