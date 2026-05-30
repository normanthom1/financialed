from __future__ import annotations

from django.conf import settings
from django.db import models

from accounts.models import SchoolClass
from curriculum.models import Objective, Strand


class Lesson(models.Model):
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lessons"
    )
    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="lessons",
    )

    # Form inputs
    year_level = models.IntegerField()
    strand = models.ForeignKey(Strand, on_delete=models.PROTECT, related_name="lessons")
    topic = models.CharField(max_length=300)
    minutes = models.IntegerField()
    class_context = models.TextField(blank=True)
    prior_knowledge = models.TextField(blank=True)
    include_te_reo = models.BooleanField(default=True)

    # Generated output (full Groq JSON)
    generated_content = models.JSONField(default=dict, blank=True)
    objectives_covered = models.ManyToManyField(Objective, related_name="lessons", blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.topic} (Year {self.year_level})"

    @property
    def has_been_generated(self) -> bool:
        return bool(self.generated_content)

    @property
    def title(self) -> str:
        return self.topic
