from django.contrib import admin
from django.urls import include, path

from lessons.views import home

urlpatterns = [
    path("", home, name="home"),
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("school/", include("accounts.urls", namespace="accounts")),
    path("lessons/", include("lessons.urls", namespace="lessons")),
    path("principal/", include("accounts.principal_urls", namespace="principal")),
]
