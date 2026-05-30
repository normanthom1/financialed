from __future__ import annotations

from django.db import models


class Strand(models.Model):
    """
    A curriculum sub-strand within NZ Year 1-10 financial education.
    Preview structure until the Ministry gazettes the real strand codes (~2026).
    """

    code = models.CharField(max_length=20, unique=True)  # e.g. "FE.MGT"
    name = models.CharField(max_length=200)
    description = models.TextField()
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "code"]

    def __str__(self) -> str:
        return f"{self.code} — {self.name}"


class Objective(models.Model):
    """
    A specific learning objective within a strand, for a year level.
    Code format: STRAND.YEAR.N  e.g. FE.MGT.4.2
    """

    strand = models.ForeignKey(Strand, on_delete=models.CASCADE, related_name="objectives")
    code = models.CharField(max_length=30, unique=True)
    year_level = models.IntegerField()
    description = models.TextField()
    sort_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["year_level", "sort_order", "code"]

    def __str__(self) -> str:
        return f"{self.code}"

    @property
    def short_description(self) -> str:
        return self.description if len(self.description) <= 90 else self.description[:87] + "…"
