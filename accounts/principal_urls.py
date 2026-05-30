from django.urls import path

from . import principal_views as v

app_name = "principal"

urlpatterns = [
    path("coverage/", v.coverage, name="coverage"),
    path("coverage/cell/", v.coverage_cell, name="coverage_cell"),
    path("report/", v.term_report, name="report"),
]
