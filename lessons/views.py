from __future__ import annotations

import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from curriculum.models import Objective, Strand

from .forms import LessonCreateForm
from .models import Lesson
from .services.groq_generator import generate_lesson
from .services.types import LessonRequest
from .topics import TOPICS_BY_YEAR

logger = logging.getLogger(__name__)


def home(request: HttpRequest) -> HttpResponse:
    ctx: dict = {}
    if request.user.is_authenticated:
        qs = Lesson.objects.filter(teacher=request.user).select_related("strand", "school_class")
        ctx["lesson_count"] = qs.count()
        ctx["recent_lessons"] = qs.order_by("-created_at")[:4]
        ctx["draft_count"] = qs.filter(generated_content={}).count()
        if request.user.is_principal and request.user.school_id:
            school_lessons = Lesson.objects.filter(teacher__school=request.user.school)
            ctx["school_lesson_count"] = school_lessons.count()
            from curriculum.models import Objective
            covered_objective_ids = set(
                school_lessons.values_list("objectives_covered", flat=True).distinct()
            )
            covered_objective_ids.discard(None)
            total_objectives = Objective.objects.count()
            covered = len(covered_objective_ids)
            ctx["coverage_pct"] = round(covered / total_objectives * 100) if total_objectives else 0
            ctx["covered_count"] = covered
            ctx["total_objectives"] = total_objectives
    return render(request, "home.html", ctx)


@login_required
def lesson_list(request: HttpRequest) -> HttpResponse:
    qs = Lesson.objects.filter(teacher=request.user).select_related("strand", "school_class")

    year = request.GET.get("year")
    strand_id = request.GET.get("strand")
    if year:
        qs = qs.filter(year_level=year)
    if strand_id:
        qs = qs.filter(strand_id=strand_id)

    ctx = {
        "lessons": qs,
        "strands": Strand.objects.all(),
        "year_choices": range(1, 11),
        "selected_year": int(year) if year else None,
        "selected_strand": int(strand_id) if strand_id else None,
    }
    if request.headers.get("HX-Request"):
        return render(request, "lessons/_list_rows.html", ctx)
    return render(request, "lessons/list.html", ctx)


@login_required
def lesson_create(request: HttpRequest) -> HttpResponse:
    existing = (
        Lesson.objects.filter(teacher=request.user)
        .exclude(generated_content={})
        .count()
    )
    if existing >= settings.FREE_LESSON_LIMIT and not request.user.is_staff:
        return redirect("lessons:paywall")

    if request.method == "POST":
        form = LessonCreateForm(request.POST, user=request.user)
        if form.is_valid():
            lesson: Lesson = form.save(commit=False)
            lesson.teacher = request.user
            lesson.save()
            return redirect("lessons:generate", pk=lesson.pk)
    else:
        form = LessonCreateForm(user=request.user)
    return render(
        request,
        "lessons/create.html",
        {"form": form, "topics_by_year": TOPICS_BY_YEAR},
    )


@login_required
def lesson_generate(request: HttpRequest, pk: int) -> HttpResponse:
    lesson = get_object_or_404(Lesson, pk=pk, teacher=request.user)
    if lesson.has_been_generated:
        return redirect("lessons:detail", pk=lesson.pk)

    if request.method == "GET":
        return render(request, "lessons/generate.html", {"lesson": lesson})

    # POST = run generation synchronously.
    candidates = list(
        Objective.objects.filter(
            strand=lesson.strand, year_level=lesson.year_level
        ).values("code", "description")
    )
    if not candidates:
        candidates = list(
            Objective.objects.filter(
                strand=lesson.strand,
                year_level__in=[lesson.year_level - 1, lesson.year_level, lesson.year_level + 1],
            ).values("code", "description")
        )

    req = LessonRequest(
        year_level=lesson.year_level,
        strand_code=lesson.strand.code,
        strand_name=lesson.strand.name,
        topic=lesson.topic,
        minutes=lesson.minutes,
        class_context=lesson.class_context,
        prior_knowledge=lesson.prior_knowledge,
        include_te_reo=lesson.include_te_reo,
        candidate_objectives=candidates,
    )

    try:
        result = generate_lesson(req)
    except Exception as e:  # noqa: BLE001
        logger.exception("Generation failed")
        messages.error(request, f"Generation failed: {e}")
        return render(
            request, "lessons/_generate_error.html", {"error": str(e), "lesson": lesson}
        )

    lesson.generated_content = result.model_dump()
    lesson.save(update_fields=["generated_content", "updated_at"])

    codes = [c for c in (result.objectives_covered or []) if c]
    if codes:
        lesson.objectives_covered.set(Objective.objects.filter(code__in=codes))

    response = HttpResponse(status=204)
    response["HX-Redirect"] = reverse("lessons:detail", args=[lesson.pk])
    return response


@login_required
def lesson_detail(request: HttpRequest, pk: int) -> HttpResponse:
    lesson = get_object_or_404(
        Lesson.objects.select_related("strand", "school_class").prefetch_related(
            "objectives_covered"
        ),
        pk=pk,
        teacher=request.user,
    )
    if not lesson.has_been_generated:
        return redirect("lessons:generate", pk=lesson.pk)
    return render(
        request, "lessons/detail.html", {"lesson": lesson, "content": lesson.generated_content}
    )


@login_required
def lesson_print(request: HttpRequest, pk: int) -> HttpResponse:
    lesson = get_object_or_404(
        Lesson.objects.select_related("strand").prefetch_related("objectives_covered"),
        pk=pk,
        teacher=request.user,
    )
    return render(
        request, "lessons/print.html", {"lesson": lesson, "content": lesson.generated_content}
    )


@login_required
@require_POST
def lesson_delete(request: HttpRequest, pk: int) -> HttpResponse:
    lesson = get_object_or_404(Lesson, pk=pk, teacher=request.user)
    lesson.delete()
    messages.info(request, "Lesson deleted.")
    return HttpResponseRedirect(reverse("lessons:list"))


@login_required
def paywall(request: HttpRequest) -> HttpResponse:
    return render(request, "lessons/paywall.html", {"limit": settings.FREE_LESSON_LIMIT})
