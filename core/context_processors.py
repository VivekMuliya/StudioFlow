def studio_context(request):
    """Global studio metadata and opening hours available across all templates."""
    return {
        "studio_name": "StudioFlow",
        "studio_tagline": "Modern Salon & Wellness Studio Management",
        "studio_hours": "Tue – Sun · 9:30 AM – 8:00 PM",
        "studio_email": "hello@studioflow.local",
        "studio_phone": "+91 98000 00000",
        "studio_phone_href": "+919800000000",
        "studio_address": "14 Atelier Lane, Navrangpura, Ahmedabad",
        "studio_schedule": [
            {"days": "Tuesday – Friday", "hours": "9:30 AM – 8:00 PM", "is_closed": False},
            {"days": "Saturday – Sunday", "hours": "9:00 AM – 8:30 PM", "is_closed": False},
            {"days": "Monday", "hours": "Closed (Rest & Prep)", "is_closed": True},
        ],
    }
