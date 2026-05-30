from __future__ import annotations

import secrets

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class School(models.Model):
    name = models.CharField(max_length=200)
    region = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class User(AbstractUser):
    # email is the login identifier; username kept blank-able for allauth
    email = models.EmailField(unique=True)
    display_name = models.CharField(max_length=120, blank=True)
    school = models.ForeignKey(
        School,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
    )
    is_principal = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    def __str__(self) -> str:
        return self.display_name or self.email


class SchoolClass(models.Model):
    """A class within a school. Avoid the python keyword 'class'.

    A class may span multiple year levels (e.g. a composite Y5/6 room), so
    `year_levels` is a JSON list of ints rather than a single int.
    """

    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name="classes")
    name = models.CharField(max_length=100)
    year_levels = models.JSONField(default=list, help_text="List of year levels, e.g. [5] or [5, 6].")

    class Meta:
        ordering = ["name"]
        unique_together = [("school", "name")]
        verbose_name = "Class"
        verbose_name_plural = "Classes"

    def __str__(self) -> str:
        return f"{self.name} (Year {self.display_years})"

    @property
    def primary_year_level(self) -> int | None:
        """The lowest year in the list — handy for sorting."""
        return min(self.year_levels) if self.year_levels else None

    @property
    def display_years(self) -> str:
        """Human-friendly: '5', '5–6' for consecutive, '4/6' otherwise."""
        if not self.year_levels:
            return "—"
        years = sorted(set(int(y) for y in self.year_levels))
        if len(years) == 1:
            return str(years[0])
        # Consecutive range -> use en-dash
        if all(years[i] + 1 == years[i + 1] for i in range(len(years) - 1)):
            return f"{years[0]}–{years[-1]}"
        return "/".join(str(y) for y in years)


class Invite(models.Model):
    """Principal invites a teacher by email; teacher signs up via the token URL."""

    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name="invites")
    email = models.EmailField()
    token = models.CharField(max_length=64, unique=True)
    invited_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="sent_invites"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)

    @classmethod
    def create_for(cls, school: School, email: str, invited_by: User) -> Invite:
        return cls.objects.create(
            school=school,
            email=email,
            token=secrets.token_urlsafe(24),
            invited_by=invited_by,
        )

    def is_accepted(self) -> bool:
        return self.accepted_at is not None

    def accept(self, user: User) -> None:
        user.school = self.school
        user.save(update_fields=["school"])
        self.accepted_at = timezone.now()
        self.save(update_fields=["accepted_at"])

    def __str__(self) -> str:
        return f"Invite<{self.email} to {self.school}>"
