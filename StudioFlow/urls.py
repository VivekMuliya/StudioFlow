"""Root URL configuration for StudioFlow."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("accounts/", include("accounts.urls")),
    path("services/", include("services.urls")),
    path("staff/", include("staff.urls")),
    path("appointments/", include("appointments.urls")),
    path("customers/", include("customers.urls")),
    path("manage/", include("admin_management.urls")),
]

# Custom error handlers
handler403 = "core.views.error_403"
handler404 = "core.views.error_404"

# Serve uploaded media files during local development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
