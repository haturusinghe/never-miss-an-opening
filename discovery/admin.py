from django.contrib import admin

from .models import Bookmark


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ("user", "opportunity", "created_at")
    list_filter = ("created_at",)
    search_fields = ("user__username", "opportunity__title", "opportunity__organization")
    list_select_related = ("user", "opportunity")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
