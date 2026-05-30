from __future__ import annotations

import csv
import io

from django import forms

from .models import School, SchoolClass


class SchoolSetupForm(forms.ModelForm):
    class Meta:
        model = School
        fields = ("name", "region")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Wellington East School"}),
            "region": forms.TextInput(attrs={"placeholder": "e.g. Wellington"}),
        }


class ClassCSVForm(forms.Form):
    file = forms.FileField(label="Class roster CSV")

    HELP = "CSV with header row: class_name,year_level"

    def parse(self) -> list[tuple[str, int]]:
        uploaded = self.cleaned_data["file"]
        raw = uploaded.read().decode("utf-8-sig")
        rdr = csv.DictReader(io.StringIO(raw))
        out: list[tuple[str, int]] = []
        for row in rdr:
            name = (row.get("class_name") or row.get("Class") or "").strip()
            year = (row.get("year_level") or row.get("Year") or "").strip()
            if not name or not year.isdigit():
                continue
            out.append((name, int(year)))
        return out


class InviteForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"placeholder": "teacher@school.nz"}))


class ClassQuickAddForm(forms.ModelForm):
    class Meta:
        model = SchoolClass
        fields = ("name", "year_level")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Room 12"}),
        }
