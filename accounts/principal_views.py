"""Principal-facing views: coverage heatmap, term report."""

from __future__ import annotations

from collections import defaultdict

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from curriculum.models import Objective, Strand
from lessons.models import Lesson

from .models import SchoolClass


def _require_principal(view):
    def _wrapped(request: HttpRequest, *args, **kwargs):
        u = request.user
        if not u.is_authenticated:
            return redirect("account_login")
        if not u.school_id or not u.is_principal:
            return redirect("home")
        return view(request, *args, **kwargs)
    return _wrapped


def _coverage_matrix(school_id: int, axis: str = "class") -> dict:
    """
    Build {objective_id: {column_key: count}} for the heatmap.
    axis = 'class' -> columns are SchoolClass objects
    axis = 'year'  -> columns are integer year levels (1..10)
    """
    lessons = Lesson.objects.filter(
        teacher__school_id=school_id
    ).prefetch_related("objectives_covered").select_related("school_class")

    counts: dict[int, dict] = defaultdict(lambda: defaultdict(int))
    for lesson in lessons:
        if axis == "class":
            col_key = lesson.school_class_id  # may be None
        else:
            col_key = lesson.year_level
        if col_key is None:
            continue
        for obj in lesson.objectives_covered.all():
            counts[obj.id][col_key] += 1

    return counts


def _cell_bucket(n: int) -> int:
    """0 -> 0, 1 -> 1, 2 -> 2, 3+ -> 3."""
    if n <= 0:
        return 0
    if n >= 3:
        return 3
    return n


@_require_principal
def coverage(request: HttpRequest) -> HttpResponse:
    axis = request.GET.get("axis", "class")
    school = request.user.school

    strands = Strand.objects.prefetch_related("objectives").all()
    if axis == "class":
        columns = list(SchoolClass.objects.filter(school=school))
        col_label = "Class"
    else:
        columns = list(range(1, 11))
        col_label = "Year"

    raw = _coverage_matrix(school.id, axis=axis)

    rows = []
    overall_uncovered = 0
    overall_objectives = 0
    for strand in strands:
        strand_rows = []
        for obj in strand.objectives.all():
            cells = []
            for col in columns:
                col_key = col.id if axis == "class" else col
                n = raw.get(obj.id, {}).get(col_key, 0)
                cells.append({"col": col, "n": n, "bucket": _cell_bucket(n)})
            strand_rows.append({"objective": obj, "cells": cells})
            overall_objectives += 1
            if not any(c["n"] for c in cells):
                overall_uncovered += 1
        rows.append({"strand": strand, "rows": strand_rows})

    pct_covered = (
        round(((overall_objectives - overall_uncovered) / overall_objectives) * 100)
        if overall_objectives
        else 0
    )

    return render(
        request,
        "principal/coverage.html",
        {
            "axis": axis,
            "col_label": col_label,
            "columns": columns,
            "rows": rows,
            "school": school,
            "pct_covered": pct_covered,
            "objectives_total": overall_objectives,
            "objectives_uncovered": overall_uncovered,
        },
    )


@_require_principal
def coverage_cell(request: HttpRequest) -> HttpResponse:
    """HTMX side-panel: lessons covering a given (objective, column) cell."""
    obj_id = request.GET.get("objective")
    col_key = request.GET.get("col")
    axis = request.GET.get("axis", "class")

    objective = get_object_or_404(Objective, pk=obj_id)
    qs = Lesson.objects.filter(
        teacher__school=request.user.school, objectives_covered=objective
    ).select_related("teacher", "school_class")

    if axis == "class":
        qs = qs.filter(school_class_id=col_key)
        col_name = SchoolClass.objects.filter(pk=col_key).first()
        col_name = col_name.name if col_name else "—"
    else:
        qs = qs.filter(year_level=col_key)
        col_name = f"Year {col_key}"

    return render(
        request,
        "principal/_cell_panel.html",
        {"objective": objective, "lessons": qs, "col_name": col_name},
    )


@_require_principal
def term_report(request: HttpRequest) -> HttpResponse:
    school = request.user.school
    axis = "class"
    raw = _coverage_matrix(school.id, axis=axis)
    columns = list(SchoolClass.objects.filter(school=school))

    strands = Strand.objects.prefetch_related("objectives").all()
    rows = []
    gaps = []
    for strand in strands:
        strand_rows = []
        for obj in strand.objectives.all():
            cells = []
            row_total = 0
            for col in columns:
                n = raw.get(obj.id, {}).get(col.id, 0)
                row_total += n
                cells.append({"col": col, "n": n, "bucket": _cell_bucket(n)})
            strand_rows.append({"objective": obj, "cells": cells, "total": row_total})
            if row_total == 0:
                gaps.append(obj)
        rows.append({"strand": strand, "rows": strand_rows})

    lessons_qs = Lesson.objects.filter(
        teacher__school=school
    ).select_related("teacher", "school_class", "strand").order_by("school_class__name", "-created_at")

    return render(
        request,
        "principal/term_report.html",
        {
            "school": school,
            "columns": columns,
            "rows": rows,
            "gaps": gaps,
            "lessons": lessons_qs,
        },
    )
