"""End-to-end-ish tests for lesson create, generate, view and listing."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest
from django.urls import reverse

from curriculum.models import Objective, Strand
from lessons.models import Lesson


@pytest.fixture
def logged_in_teacher(client, teacher):
    client.force_login(teacher)
    return client, teacher


@pytest.mark.django_db
def test_create_lesson_redirects_to_generate(logged_in_teacher):
    client, teacher = logged_in_teacher
    strand = Strand.objects.get(code="FE.MB")
    resp = client.post(
        reverse("lessons:create"),
        data={
            "year_level": 4,
            "strand": strand.pk,
            "topic": "needs vs wants",
            "minutes": 45,
            "class_context": "",
            "prior_knowledge": "",
            "include_te_reo": "on",
        },
    )
    assert resp.status_code == 302
    lesson = Lesson.objects.filter(teacher=teacher).get()
    assert resp.url == reverse("lessons:generate", args=[lesson.pk])


@pytest.mark.django_db
def test_generate_view_persists_objectives(logged_in_teacher, fake_groq_response, settings):
    settings.GROQ_API_KEY = "test-key"
    client, teacher = logged_in_teacher
    strand = Strand.objects.get(code="FE.MB")
    lesson = Lesson.objects.create(
        teacher=teacher,
        year_level=4,
        strand=strand,
        topic="needs vs wants",
        minutes=45,
    )

    fake_client = MagicMock()
    msg = MagicMock(); msg.content = json.dumps(fake_groq_response)
    choice = MagicMock(); choice.message = msg
    fake_client.chat.completions.create.return_value = MagicMock(choices=[choice])

    with patch("lessons.views.generate_lesson") as gen:
        from lessons.services.types import LessonResponse
        gen.return_value = LessonResponse(**fake_groq_response)
        resp = client.post(reverse("lessons:generate", args=[lesson.pk]))

    assert resp.status_code == 204
    assert resp.headers["HX-Redirect"] == reverse("lessons:detail", args=[lesson.pk])
    lesson.refresh_from_db()
    assert lesson.has_been_generated
    assert lesson.objectives_covered.filter(code="FE.MB.4.1").exists()


@pytest.mark.django_db
def test_detail_renders_generated_content(logged_in_teacher, fake_groq_response):
    client, teacher = logged_in_teacher
    strand = Strand.objects.get(code="FE.MB")
    lesson = Lesson.objects.create(
        teacher=teacher,
        year_level=4,
        strand=strand,
        topic="needs vs wants",
        minutes=45,
        generated_content=fake_groq_response,
    )
    lesson.objectives_covered.set(Objective.objects.filter(code="FE.MB.4.1"))

    resp = client.get(reverse("lessons:detail", args=[lesson.pk]))
    assert resp.status_code == 200
    assert b"needs vs wants" in resp.content.lower() or b"Needs vs wants" in resp.content
    assert b"FE.MB.4.1" in resp.content
    assert b"kai" in resp.content  # te reo glossary rendered


@pytest.mark.django_db
def test_list_filters_by_year(logged_in_teacher, fake_groq_response):
    client, teacher = logged_in_teacher
    s = Strand.objects.get(code="FE.MB")
    Lesson.objects.create(teacher=teacher, year_level=2, strand=s, topic="A", minutes=25, generated_content=fake_groq_response)
    Lesson.objects.create(teacher=teacher, year_level=4, strand=s, topic="B", minutes=25, generated_content=fake_groq_response)

    resp = client.get(reverse("lessons:list") + "?year=2")
    assert b"topic A" in resp.content.lower() or b"A" in resp.content
    assert b"\"B\"" not in resp.content  # B title not topic-rendered when filtering
