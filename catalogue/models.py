from django.conf import settings
from django.db import models


class Source(models.Model):
    class Kind(models.TextChoices):
        PROFESSOR = "professor", "Professor"
        LAB = "lab", "Research lab"
        ORGANIZATION = "organization", "Organization"

    name = models.CharField(max_length=200)
    kind = models.CharField(max_length=20, choices=Kind.choices)
    homepage = models.URLField(max_length=500, blank=True)
    followers = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through="Follow", related_name="followed_sources"
    )

    def __str__(self):
        return self.name


class WatchPage(models.Model):
    source = models.ForeignKey(
        Source, on_delete=models.CASCADE, related_name="watch_pages"
    )
    url = models.URLField(max_length=500, unique=True)
    last_successful_check = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.source} - {self.url}"


class Follow(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="follows"
    )
    source = models.ForeignKey(Source, on_delete=models.CASCADE, related_name="follows")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "source"], name="unique_follow_per_user_source"
            )
        ]

    def __str__(self):
        return f"{self.user} follows {self.source}"


class Opportunity(models.Model):
    watch_page = models.ForeignKey(
        WatchPage,
        on_delete=models.SET_NULL,
        related_name="opportunities",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=255)
    organization = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    url = models.URLField(max_length=500)
    deadline = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.organization}"
