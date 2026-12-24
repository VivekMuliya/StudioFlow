from django.contrib import admin

from .models import StaffProfile


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    list_display = ("display_name", "title", "specialty", "experience_years", "is_available")
    list_filter = ("is_available", "title")
    search_fields = ("user__first_name", "user__last_name", "user__username", "specialty")
