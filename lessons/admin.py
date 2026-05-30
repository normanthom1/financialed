from django.contrib import admin

from .models import Lesson


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("topic", "year_level", "strand", "teacher", "school_class", "created_at")
    list_filter = ("year_level", "strand", "school_class__school")
    search_fields = ("topic", "teacher__email")
    autocomplete_fields = ("teacher", "strand", "school_class")
    filter_horizontal = ("objectives_covered",)
