from .models import Bookmark


def set_bookmark(*, user, opportunity, saved):
    if saved:
        Bookmark.objects.get_or_create(user=user, opportunity=opportunity)
    else:
        Bookmark.objects.filter(user=user, opportunity=opportunity).delete()
