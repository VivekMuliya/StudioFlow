from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Service, ServiceCategory


def service_list(request):
    categories = ServiceCategory.objects.all()
    selected_slug = request.GET.get("category", "").strip()
    query = request.GET.get("q", "").strip()

    services = Service.objects.select_related("category").filter(is_active=True)

    active_category = None
    if selected_slug:
        active_category = ServiceCategory.objects.filter(slug=selected_slug).first()
        if active_category:
            services = services.filter(category=active_category)
        else:
            services = services.none()

    if query:
        services = services.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        )

    return render(
        request,
        "services/service_list.html",
        {
            "categories": categories,
            "services": services,
            "active_category": active_category,
            "selected_slug": selected_slug,
            "query": query,
        },
    )


def service_detail(request, slug):
    service = get_object_or_404(
        Service.objects.select_related("category"),
        slug=slug,
        is_active=True,
    )
    related_services = (
        Service.objects.filter(category=service.category, is_active=True)
        .exclude(pk=service.pk)[:3]
    )
    return render(
        request,
        "services/service_detail.html",
        {
            "service": service,
            "related_services": related_services,
        },
    )
