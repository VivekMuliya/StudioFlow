from django.shortcuts import get_object_or_404, render

from .models import StaffProfile


def staff_list(request):
    members = StaffProfile.objects.select_related("user").filter(is_available=True)
    return render(request, "staff/staff_list.html", {"members": members})


def staff_detail(request, pk):
    member = get_object_or_404(
        StaffProfile.objects.select_related("user"),
        pk=pk,
        is_available=True,
    )
    return render(request, "staff/staff_detail.html", {"member": member})
