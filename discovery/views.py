from django.contrib.auth.decorators import login_required
from django.db.models import Exists, OuterRef, Value
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from catalogue.models import Opportunity
from .models import Bookmark
from .services import set_bookmark


@login_required
def dashboard(request):
    saved = Bookmark.objects.filter(user=request.user, opportunity_id=OuterRef("pk"))
    opportunities = Opportunity.objects.annotate(is_saved=Exists(saved)).order_by(
        "-created_at", "-pk"
    )
    return render(request, "dashboard.html", {"opportunities": opportunities, "saved_only": False})


@login_required
def saved_opportunities(request):
    opportunities = (
        Opportunity.objects.filter(bookmarks__user=request.user)
        .annotate(is_saved=Value(True))
        .order_by("-bookmarks__created_at", "-pk")
    )
    return render(request, "dashboard.html", {"opportunities": opportunities, "saved_only": True})


@login_required
@require_POST
def bookmark(request, opportunity_id):
    action = request.POST.get("action")
    if action not in ("save", "unsave"):
        return HttpResponseBadRequest("Expected save or unsave.")
    opportunity = get_object_or_404(Opportunity, pk=opportunity_id)
    set_bookmark(user=request.user, opportunity=opportunity, saved=action == "save")
    if request.POST.get("origin") == "saved":
        return redirect("saved")
    return redirect(f"{reverse('dashboard')}#opportunity-{opportunity.pk}")
