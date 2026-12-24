def studio_context(request):
    """Global studio metadata available in all templates."""
    return {
        "studio_name": "StudioFlow",
        "studio_tagline": "Modern Salon & Wellness Studio Management",
        "studio_hours": "Tue – Sun · 9:30 AM – 8:00 PM",
        "studio_email": "hello@studioflow.local",
        "studio_phone": "+91 98000 00000",
        "studio_address": "14 Atelier Lane, Navrangpura, Ahmedabad",
    }
