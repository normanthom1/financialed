# Generated for multi-year SchoolClass support.
# Adds year_levels, copies year_level -> [year_level], then drops year_level.

from django.db import migrations, models


def copy_year_level_to_list(apps, schema_editor):
    SchoolClass = apps.get_model("accounts", "SchoolClass")
    for cls in SchoolClass.objects.all():
        # year_level is still on the row at this point (migration order).
        cls.year_levels = [cls.year_level] if cls.year_level is not None else []
        cls.save(update_fields=["year_levels"])


def copy_list_back(apps, schema_editor):
    SchoolClass = apps.get_model("accounts", "SchoolClass")
    for cls in SchoolClass.objects.all():
        if cls.year_levels:
            cls.year_level = min(cls.year_levels)
            cls.save(update_fields=["year_level"])


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0001_initial"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="schoolclass",
            options={
                "ordering": ["name"],
                "verbose_name": "Class",
                "verbose_name_plural": "Classes",
            },
        ),
        migrations.AddField(
            model_name="schoolclass",
            name="year_levels",
            field=models.JSONField(default=list, help_text="List of year levels, e.g. [5] or [5, 6]."),
        ),
        migrations.RunPython(copy_year_level_to_list, copy_list_back),
        migrations.RemoveField(
            model_name="schoolclass",
            name="year_level",
        ),
    ]
