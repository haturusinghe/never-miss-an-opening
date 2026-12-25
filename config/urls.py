from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import RedirectView

from catalogue.views import follow_source, following
from discovery.views import bookmark, dashboard, discover, saved_opportunities, update_status

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="dashboard"), name="home"),
    path("admin/", admin.site.urls),
    path("login/", auth_views.LoginView.as_view(redirect_authenticated_user=True), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", dashboard, name="dashboard"),
    path("following/", following, name="following"),
    path("sources/<int:source_id>/follow/", follow_source, name="follow_source"),
    path("discover/", discover, name="discover"),
    path("opportunities/<int:opportunity_id>/status/", update_status, name="update_status"),
    path("saved/", saved_opportunities, name="saved"),
    path("opportunities/<int:opportunity_id>/bookmark/", bookmark, name="bookmark"),
]
