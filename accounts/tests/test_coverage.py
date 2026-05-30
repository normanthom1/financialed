"""Tests for the principal coverage heatmap aggregation."""

from __future__ import annotations

import pytest
from django.urls import reverse

from accounts.models import SchoolClass
from curriculum.models import Objective, Strand
from lessons.models import Lesson


@pytest.mark.django_db
def test_coverage_renders_with_cells(client, principal_with_school):
    client.force_login(principal_with_school)
    resp = client.get(reverse("principal:coverage"))
    assert resp.status_code == 200
    assert b"Room A" in resp.content
    assert b"FE.MB" in resp.content


@pytest.mark.django_db
def test_coverage_cell_counts_lessons(client, principal_with_school):
    school = principal_with_school.school
    cls = SchoolClass.objects.filter(school=school, name="Room A").get()
    obj = Objective.objects.get(code="FE.MB.4.1")
    strand = Strand.objects.get(code="FE.MB")

    lesson = Lesson.objects.create(
        teacher=principal_with_school,
        school_class=cls,
        year_level=4,
        strand=strand,
        topic="needs/wants",
        minutes=45,
        generated_content={"learning_intentions": ["x"], "success_criteria": ["y"], "objectives_covered": ["FE.MB.4.1"], "lesson_outline": [], "worksheet_questions": [], "exit_ticket": []},
    )
    lesson.objectives_covered.set([obj])

    client.force_login(principal_with_school)
    resp = client.get(
        reverse("principal:coverage_cell") + f"?objective={obj.pk}&col={cls.pk}&axis=class"
    )
    assert resp.status_code == 200
    assert b"needs/wants" in resp.content


@pytest.mark.django_db
def test_non_principal_redirected_from_coverage(client, teacher):
    client.force_login(teacher)
    resp = client.get(reverse("principal:coverage"))
    assert resp.status_code == 302
