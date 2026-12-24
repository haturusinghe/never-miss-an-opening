from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from catalogue.models import Opportunity


@login_required
def dashboard(request):
    opportunities = Opportunity.objects.order_by("-created_at", "-pk")
    return render(request, "dashboard.html", {"opportunities": opportunities})
