from .models import Follow


def set_follow(*, user, source, following):
    if following:
        Follow.objects.get_or_create(user=user, source=source)
    else:
        Follow.objects.filter(user=user, source=source).delete()
