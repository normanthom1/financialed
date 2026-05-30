"""
Groq-backed lesson plan generator.

Wraps the Groq Python SDK with a single public function `generate_lesson(req)`
returning a `LessonResponse`. Caches by hash of the request payload so common
(year, strand, topic, minutes) combinations don't burn tokens repeatedly.
"""

from __future__ import annotations

import hashlib
import json
import logging

from django.conf import settings
from django.core.cache import cache
from groq import Groq

from .types import LessonRequest, LessonResponse

logger = logging.getLogger(__name__)

CACHE_TTL = 60 * 60 * 24 * 30  # 30 days

SYSTEM_PROMPT = """You are an experienced New Zealand primary/secondary teacher
mentor specialising in the Y1–10 financial education strand of the refreshed
social sciences curriculum (gazetted 2026, required from 2027).

You draft single-lesson plans that:
- Are written in plain NZ English (use NZ spelling: organise, colour, recognise).
- Use NZ contexts: dollars, GST, KiwiSaver, EFTPOS, koha, kai, supermarkets like
  PAK'nSAVE / New World / Countdown — never US contexts.
- Are warm, practical and respectful of teacher time. No filler, no preamble.
- Stay age-appropriate for the year level given.
- Honour Te Tiriti and te ao Māori where relevant (concepts of manaakitanga,
  whanaungatanga, koha).

Always return STRICT JSON matching the schema you'll be given. No prose
outside the JSON. No markdown code fences."""


JSON_SCHEMA_INSTRUCTIONS = """Return JSON with EXACTLY this top-level shape:

{
  "learning_intentions": ["...", "..."],
  "success_criteria": ["...", "..."],
  "objectives_covered": ["FE.XXX.N.N", ...],   // codes from candidate list only
  "lesson_outline": [
    {"name": "Hook", "minutes": 3, "teacher_actions": ["..."], "student_tasks": ["..."]},
    {"name": "Main", "minutes": N, "teacher_actions": ["..."], "student_tasks": ["..."]},
    {"name": "Wrap", "minutes": 5, "teacher_actions": ["..."], "student_tasks": ["..."]}
  ],
  "worksheet_questions": [{"question": "...", "answer": "..."}],
  "exit_ticket": [{"prompt": "...", "expected": "..."}],
  "differentiation": {"extension": ["..."], "support": ["..."]},
  "te_reo_glossary": [{"term": "pūtea", "translation": "money / funds", "usage_note": "Common in financial contexts."}],
  "suggested_resources": [{"provider": "Banqer Primary", "title": "...", "why": "..."}]
}

Rules:
- lesson_outline minutes must add to roughly the requested lesson length.
- worksheet_questions: 4–6 items.
- exit_ticket: 2–3 quick checks.
- te_reo_glossary: 3–5 items if requested, otherwise empty list.
- suggested_resources: 1–3 from these free NZ providers only: Banqer Primary,
  Banqer High, Sorted in Schools, MoneyTime, Young Enterprise.
- objectives_covered: ONLY use codes from the candidate list provided. Do NOT
  invent codes. Pick the 1–4 that this lesson actually addresses."""


def _cache_key(req: LessonRequest) -> str:
    h = hashlib.sha256(req.cache_key_payload().encode("utf-8")).hexdigest()
    return f"lesson:gen:{h}"


def _build_user_prompt(req: LessonRequest) -> str:
    candidates = "\n".join(
        f"  - {o['code']}: {o['description']}" for o in req.candidate_objectives
    ) or "  (no candidate objectives — generate without auto-tagging)"

    return f"""Plan a single financial education lesson.

Year level: Year {req.year_level}
Strand: {req.strand_code} — {req.strand_name}
Topic: {req.topic}
Length: {req.minutes} minutes
Class context: {req.class_context or "Not specified"}
Prior knowledge: {req.prior_knowledge or "Not specified"}
Te reo Māori glossary requested: {"yes" if req.include_te_reo else "no"}

Candidate curriculum objectives (for objectives_covered — choose from these only):
{candidates}

{JSON_SCHEMA_INSTRUCTIONS}"""


def generate_lesson(req: LessonRequest, *, client: Groq | None = None) -> LessonResponse:
    """Generate a lesson plan via Groq, caching the result."""
    key = _cache_key(req)
    cached = cache.get(key)
    if cached:
        logger.info("Cache hit for %s", key)
        return LessonResponse(**cached)

    api_key = settings.GROQ_API_KEY
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured. Set it in .env.")

    client = client or Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_user_prompt(req)},
        ],
        response_format={"type": "json_object"},
        temperature=0.4,
        max_tokens=4096,
    )

    raw = completion.choices[0].message.content or "{}"
    data = json.loads(raw)
    response = LessonResponse(**data)
    cache.set(key, response.model_dump(), CACHE_TTL)
    return response
