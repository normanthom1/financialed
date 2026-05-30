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
    """A class within a school. Avoid the python keyword 'class'."""

    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name="classes")
    name = models.CharField(max_length=100)
    year_level = models.IntegerField()

    class Meta:
        ordering = ["year_level", "name"]
        unique_together = [("school", "name")]
        verbose_name = "Class"
        verbose_name_plural = "Classes"

    def __str__(self) -> str:
        return f"{self.name} (Year {self.year_level})"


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
