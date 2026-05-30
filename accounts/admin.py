from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import Invite, School, SchoolClass, User


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ("name", "region", "created_at")
    search_fields = ("name", "region")


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ("name", "display_years", "school")
    list_filter = ("school",)
    search_fields = ("name", "school__name")

    @admin.display(description="Years")
    def display_years(self, obj: SchoolClass) -> str:
        return f"Y{obj.display_years}"


@admin.register(Invite)
class InviteAdmin(admin.ModelAdmin):
    list_display = ("email", "school", "invited_by", "accepted_at", "created_at")
    list_filter = ("school", "accepted_at")
    search_fields = ("email",)


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    ordering = ("email",)
    list_display = ("email", "display_name", "school", "is_principal", "is_staff")
    list_filter = ("is_principal", "is_staff", "school")
    search_fields = ("email", "display_name")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Profile", {"fields": ("display_name", "school", "is_principal")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "password1", "password2")}),
    )
