from django.conf import settings
from django.db import models


class Bookmark(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    opportunity = models.ForeignKey(
        "catalogue.Opportunity",
        on_delete=models.CASCADE,
        related_name="bookmarks",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "opportunity"],
                name="unique_bookmark_per_user_opportunity",
            ),
        ]

    def __str__(self):
        return f"{self.user} saved {self.opportunity}"


class Application(models.Model):
    class Status(models.TextChoices):
        PREPARING = "preparing", "Preparing"
        APPLIED = "applied", "Applied"
        INTERVIEW = "interview", "Interview"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="applications",
    )
    opportunity = models.ForeignKey(
        "catalogue.Opportunity",
        on_delete=models.CASCADE,
        related_name="applications",
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PREPARING)
    submitted_on = models.DateField(null=True, blank=True)
    interview_on = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "opportunity"],
                name="unique_application_per_user_opportunity",
            ),
        ]

    def __str__(self):
        return f"{self.user} - {self.opportunity} ({self.get_status_display()})"
