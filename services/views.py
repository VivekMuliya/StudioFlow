from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from .models import Service, ServiceCategory

SORT_OPTIONS = {
    "featured": ("-is_featured", "category__display_order", "name"),
    "price_asc": ("price", "name"),
    "price_desc": ("-price", "name"),
    "duration": ("duration_minutes", "name"),
}


def service_list(request):
    categories = ServiceCategory.objects.annotate(
        active_service_count=Count("services", filter=Q(services__is_active=True))
    ).order_by("display_order", "name")

    selected_slug = request.GET.get("category", "").strip()
    query = request.GET.get("q", "").strip()
    sort_key = request.GET.get("sort", "featured").strip()
    if sort_key not in SORT_OPTIONS:
        sort_key = "featured"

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

    services = services.order_by(*SORT_OPTIONS[sort_key])

    return render(
        request,
        "services/service_list.html",
        {
            "categories": categories,
            "services": services,
            "active_category": active_category,
            "selected_slug": selected_slug,
            "query": query,
            "sort_key": sort_key,
            "total_active_count": Service.objects.filter(is_active=True).count(),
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
