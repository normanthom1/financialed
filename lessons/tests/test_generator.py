"""Tests for the Groq lesson generator service, with a fake client."""

from __future__ import annotations

import json
from unittest.mock import MagicMock

import pytest

from lessons.services.groq_generator import generate_lesson
from lessons.services.types import LessonRequest


def _fake_client(payload: dict) -> MagicMock:
    client = MagicMock()
    msg = MagicMock()
    msg.content = json.dumps(payload)
    choice = MagicMock()
    choice.message = msg
    completion = MagicMock()
    completion.choices = [choice]
    client.chat.completions.create.return_value = completion
    return client


@pytest.mark.django_db
def test_generate_lesson_returns_parsed_response(fake_groq_response, settings):
    settings.GROQ_API_KEY = "test-key"
    req = LessonRequest(
        year_level=4,
        strand_code="FE.MB",
        strand_name="Money Basics",
        topic="needs vs wants",
        minutes=45,
        candidate_objectives=[
            {"code": "FE.MB.4.1", "description": "Distinguish needs, wants and obligations."},
        ],
    )
    client = _fake_client(fake_groq_response)
    result = generate_lesson(req, client=client)

    assert "needs" in result.learning_intentions[0].lower()
    assert result.objectives_covered == ["FE.MB.4.1"]
    assert len(result.lesson_outline) == 3
    assert result.te_reo_glossary[0].term == "kai"


@pytest.mark.django_db
def test_generate_lesson_caches_result(fake_groq_response, settings):
    settings.GROQ_API_KEY = "test-key"
    req = LessonRequest(
        year_level=4,
        strand_code="FE.MB",
        strand_name="Money Basics",
        topic="cache-test-topic",
        minutes=45,
    )
    client = _fake_client(fake_groq_response)
    generate_lesson(req, client=client)
    generate_lesson(req, client=client)
    # second call hits cache, so the underlying chat.completions.create runs only once
    assert client.chat.completions.create.call_count == 1
