from django.contrib import admin

from .models import Follow, Opportunity, Source, WatchPage


class WatchPageInline(admin.TabularInline):
    model = WatchPage
    extra = 1
    readonly_fields = ("last_successful_check",)


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "homepage")
    list_filter = ("kind",)
    search_fields = ("name", "homepage")
    inlines = (WatchPageInline,)


@admin.register(WatchPage)
class WatchPageAdmin(admin.ModelAdmin):
    list_display = ("url", "source", "last_successful_check")
    list_filter = ("source__kind", "last_successful_check")
    search_fields = ("url", "source__name")
    readonly_fields = ("last_successful_check",)
    autocomplete_fields = ("source",)
    list_select_related = ("source",)


@admin.register(Opportunity)
class OpportunityAdmin(admin.ModelAdmin):
    list_display = ("title", "organization", "deadline", "watch_page", "created_at")
    list_filter = ("deadline", "created_at")
    search_fields = ("title", "organization", "description", "watch_page__source__name")
    autocomplete_fields = ("watch_page",)
    list_select_related = ("watch_page__source",)


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ("user", "source", "created_at")
    list_filter = ("source__kind", "created_at")
    search_fields = ("user__username", "source__name")
    list_select_related = ("user", "source")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
