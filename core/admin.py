from django.contrib import admin

from .models import ContactInquiry


@admin.register(ContactInquiry)
class ContactInquiryAdmin(admin.ModelAdmin):
    list_display = ("subject", "name", "email", "topic", "phone", "is_resolved", "created_at")
    list_filter = ("topic", "is_resolved", "created_at")
    search_fields = ("subject", "name", "email", "phone", "message")
    readonly_fields = ("created_at",)
