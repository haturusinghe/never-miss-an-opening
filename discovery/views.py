from django.contrib.auth.decorators import login_required
from django.db.models import Exists, F, OuterRef, Subquery, Value
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from catalogue.models import Opportunity
from .models import Application, Bookmark
from .services import set_application_status, set_bookmark


@login_required
def dashboard(request):
    today = timezone.localdate()
    status = Application.Status
    saved = Bookmark.objects.filter(user=request.user, opportunity_id=OuterRef("pk"))
    applications = Application.objects.filter(user=request.user, opportunity_id=OuterRef("pk"))
    opportunities = (
        Opportunity.objects.annotate(
            is_saved=Exists(saved),
            progress=Subquery(applications.values("status")[:1]),
        )
        .filter(Exists(saved) | Exists(applications))
        .order_by(F("deadline").asc(nulls_last=True), "title", "pk")
    )
    upcoming, active, other, past, history = [], [], [], [], []
    for item in opportunities:
        if item.progress in (status.ACCEPTED, status.REJECTED, status.WITHDRAWN):
            history.append(item)
        elif item.progress in (status.APPLIED, status.INTERVIEW):
            active.append(item)
        elif item.deadline:
            item.days_left = (item.deadline - today).days
            if item.days_left < 0:
                past.append(item)
            else:
                upcoming.append(item)
        elif item.progress == status.PREPARING:
            active.append(item)
        else:
            other.append(item)

    sections = [
        ("Upcoming deadlines", upcoming, "No upcoming deadlines."),
        ("Applications in progress", active, ""),
        ("Other saved opportunities", other, ""),
        ("Past deadlines", past, ""),
        ("Application history", history, ""),
    ]
    return render(request, "dashboard.html", {
        "sections": sections,
        "statuses": status.choices,
        "has_items": any((upcoming, active, other, past, history)),
    })


@login_required
@require_POST
def update_status(request, opportunity_id):
    status = request.POST.get("status")
    if status not in Application.Status.values:
        return HttpResponseBadRequest("Unknown application status.")
    set_application_status(user=request.user, opportunity_id=opportunity_id, status=status)
    return redirect(f"{reverse('dashboard')}#opportunity-{opportunity_id}")


@login_required
def discover(request):
    saved = Bookmark.objects.filter(user=request.user, opportunity_id=OuterRef("pk"))
    opportunities = Opportunity.objects.annotate(is_saved=Exists(saved)).order_by(
        "-created_at", "-pk"
    )
    return render(request, "opportunities.html", {"opportunities": opportunities, "saved_only": False})


@login_required
def saved_opportunities(request):
    opportunities = (
        Opportunity.objects.filter(bookmarks__user=request.user)
        .annotate(is_saved=Value(True))
        .order_by("-bookmarks__created_at", "-pk")
    )
    return render(request, "opportunities.html", {"opportunities": opportunities, "saved_only": True})


@login_required
@require_POST
def bookmark(request, opportunity_id):
    action = request.POST.get("action")
    if action not in ("save", "unsave"):
        return HttpResponseBadRequest("Expected save or unsave.")
    opportunity = get_object_or_404(Opportunity, pk=opportunity_id)
    set_bookmark(user=request.user, opportunity=opportunity, saved=action == "save")
    if request.POST.get("origin") == "dashboard":
        return redirect("dashboard")
    if request.POST.get("origin") == "saved":
        return redirect("saved")
    return redirect(f"{reverse('discover')}#opportunity-{opportunity.pk}")
