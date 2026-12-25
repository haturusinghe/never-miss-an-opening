from django.http import Http404

from .models import Application, Bookmark


def set_bookmark(*, user, opportunity, saved):
    if saved:
        Bookmark.objects.get_or_create(user=user, opportunity=opportunity)
    else:
        Bookmark.objects.filter(user=user, opportunity=opportunity).delete()


def set_application_status(*, user, opportunity_id, status):
    owned = {"user": user, "opportunity_id": opportunity_id}
    if not (Bookmark.objects.filter(**owned).exists() or Application.objects.filter(**owned).exists()):
        raise Http404
    Application.objects.update_or_create(**owned, defaults={"status": status})
