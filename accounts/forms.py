from __future__ import annotations

import csv
import io
import re

from django import forms

from .models import School, SchoolClass

YEAR_CHOICES = [(y, f"Year {y}") for y in range(1, 11)]


def _parse_year_string(raw: str) -> list[int]:
    """Permissively parse a years string into a sorted unique list.

    Accepts: "5", "5,6", "5/6", "5-6", "5 6", "Y5-6", "Year 5/6".
    Ranges expand (e.g. "5-7" -> [5, 6, 7]).
    """
    if not raw:
        return []
    cleaned = re.sub(r"[Yy](?:ear)?\s*", "", raw)
    tokens = re.split(r"[\s,/]+", cleaned.strip())
    years: set[int] = set()
    for tok in tokens:
        if not tok:
            continue
        if "-" in tok or "–" in tok:
            parts = re.split(r"[-–]", tok)
            try:
                a, b = int(parts[0]), int(parts[1])
                for y in range(min(a, b), max(a, b) + 1):
                    if 1 <= y <= 10:
                        years.add(y)
            except (ValueError, IndexError):
                continue
        else:
            try:
                y = int(tok)
                if 1 <= y <= 10:
                    years.add(y)
            except ValueError:
                continue
    return sorted(years)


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

    HELP = "CSV with header row: class_name,year_levels (accepts '5', '5/6', or '5-7')."

    def parse(self) -> list[tuple[str, list[int]]]:
        uploaded = self.cleaned_data["file"]
        raw = uploaded.read().decode("utf-8-sig")
        rdr = csv.DictReader(io.StringIO(raw))
        out: list[tuple[str, list[int]]] = []
        for row in rdr:
            name = (row.get("class_name") or row.get("Class") or "").strip()
            years_raw = (
                row.get("year_levels")
                or row.get("years")
                or row.get("year_level")
                or row.get("Year")
                or ""
            )
            years = _parse_year_string(str(years_raw))
            if not name or not years:
                continue
            out.append((name, years))
        return out


class InviteForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"placeholder": "teacher@school.nz"}))


class ClassQuickAddForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"placeholder": "Room 12"}),
    )
    year_levels = forms.MultipleChoiceField(
        choices=YEAR_CHOICES,
        widget=forms.CheckboxSelectMultiple,
    )

    def clean_year_levels(self) -> list[int]:
        return sorted({int(y) for y in self.cleaned_data["year_levels"]})

    def save(self, school) -> SchoolClass:
        return SchoolClass.objects.create(
            school=school,
            name=self.cleaned_data["name"],
            year_levels=self.cleaned_data["year_levels"],
        )
