from django.urls import path

from . import views

app_name = "lessons"

urlpatterns = [
    path("", views.lesson_list, name="list"),
    path("new/", views.lesson_create, name="create"),
    path("paywall/", views.paywall, name="paywall"),
    path("<int:pk>/", views.lesson_detail, name="detail"),
    path("<int:pk>/generate/", views.lesson_generate, name="generate"),
    path("<int:pk>/print/", views.lesson_print, name="print"),
    path("<int:pk>/delete/", views.lesson_delete, name="delete"),
]
