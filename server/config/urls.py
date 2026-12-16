from django.urls import include, path

from cafe.views import health

urlpatterns = [
    path("api/health/", health, name="health"),
    path("api/", include("cafe.urls")),
]
