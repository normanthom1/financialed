"""Shared pytest fixtures."""

from __future__ import annotations

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command


@pytest.fixture(autouse=True)
def _ensure_curriculum(db):
    """Make sure every test has the curriculum loaded."""
    call_command("load_curriculum")


@pytest.fixture
def teacher(db):
    User = get_user_model()
    u = User.objects.create_user(
        email="teacher@test.local", password="testpass123", username="teacher@test.local"
    )
    return u


@pytest.fixture
def principal_with_school(db):
    from accounts.models import School, SchoolClass

    User = get_user_model()
    school = School.objects.create(name="Test School", region="Wellington")
    SchoolClass.objects.create(school=school, name="Room A", year_levels=[4])
    SchoolClass.objects.create(school=school, name="Room B", year_levels=[6, 7])
    p = User.objects.create_user(
        email="principal@test.local",
        password="testpass123",
        username="principal@test.local",
        school=school,
        is_principal=True,
    )
    return p


@pytest.fixture
def fake_groq_response():
    """A LessonResponse-shaped dict to return from a mocked Groq client."""
    return {
        "learning_intentions": ["Understand needs vs wants."],
        "success_criteria": ["I can sort items into needs and wants."],
        "objectives_covered": ["FE.MB.4.1"],
        "lesson_outline": [
            {"name": "Hook", "minutes": 3, "teacher_actions": ["Show grocery photo."], "student_tasks": ["Brainstorm."]},
            {"name": "Main", "minutes": 35, "teacher_actions": ["Sort game."], "student_tasks": ["Sort cards."]},
            {"name": "Wrap", "minutes": 5, "teacher_actions": ["Discuss."], "student_tasks": ["Share."]},
        ],
        "worksheet_questions": [{"question": "Name 3 needs.", "answer": "Food, shelter, water."}],
        "exit_ticket": [{"prompt": "One need, one want.", "expected": "Anything reasonable."}],
        "differentiation": {"extension": ["Add wants vs obligations."], "support": ["Use picture cards."]},
        "te_reo_glossary": [{"term": "kai", "translation": "food", "usage_note": "A core need."}],
        "suggested_resources": [{"provider": "Banqer Primary", "title": "Lesson 2", "why": "Reinforces needs/wants."}],
    }
