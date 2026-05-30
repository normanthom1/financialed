from django.contrib import admin

from .models import Objective, Strand


@admin.register(Strand)
class StrandAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "sort_order")
    search_fields = ("code", "name")


@admin.register(Objective)
class ObjectiveAdmin(admin.ModelAdmin):
    list_display = ("code", "year_level", "strand", "short_description")
    list_filter = ("year_level", "strand")
    search_fields = ("code", "description")
