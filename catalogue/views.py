from django.contrib.auth.decorators import login_required
from django.db.models import Exists, OuterRef
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Follow, Source
from .services import set_follow


@login_required
def following(request):
    follows = Follow.objects.filter(user=request.user, source_id=OuterRef("pk"))
    sources = (
        Source.objects.annotate(is_followed=Exists(follows))
        .prefetch_related("watch_pages")
        .order_by("name", "pk")
    )
    watchlist, explore = [], []
    for source in sources:
        group = watchlist if source.is_followed else explore
        group.append(source)
    return render(request, "following.html", {"watchlist": watchlist, "explore": explore})


@login_required
@require_POST
def follow_source(request, source_id):
    action = request.POST.get("action")
    if action not in ("follow", "unfollow"):
        return HttpResponseBadRequest("Expected follow or unfollow.")
    source = get_object_or_404(Source, pk=source_id)
    set_follow(user=request.user, source=source, following=action == "follow")
    return redirect("following")
