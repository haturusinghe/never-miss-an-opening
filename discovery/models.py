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
