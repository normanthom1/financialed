from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("setup/", views.school_setup, name="setup"),
    path("classes/", views.classes_manage, name="classes"),
    path("invites/", views.invites_manage, name="invites"),
    path("join/<str:token>/", views.invite_accept, name="invite_accept"),
]
