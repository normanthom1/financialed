from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import ClassCSVForm, ClassQuickAddForm, InviteForm, SchoolSetupForm
from .models import Invite, SchoolClass


@login_required
def school_setup(request: HttpRequest) -> HttpResponse:
    """Create a school and become its principal."""
    if request.user.school_id:
        return redirect("accounts:classes")

    if request.method == "POST":
        form = SchoolSetupForm(request.POST)
        if form.is_valid():
            school = form.save()
            request.user.school = school
            request.user.is_principal = True
            request.user.save(update_fields=["school", "is_principal"])
            messages.success(request, f"Welcome, {school.name} — you're set up as principal.")
            return redirect("accounts:classes")
    else:
        form = SchoolSetupForm()
    return render(request, "accounts/school_setup.html", {"form": form})


@login_required
def classes_manage(request: HttpRequest) -> HttpResponse:
    if not request.user.school_id:
        return redirect("accounts:setup")

    csv_form = ClassCSVForm()
    add_form = ClassQuickAddForm()

    if request.method == "POST":
        if "csv_upload" in request.POST or request.FILES:
            csv_form = ClassCSVForm(request.POST, request.FILES)
            if csv_form.is_valid():
                created = 0
                for name, year in csv_form.parse():
                    _, was_new = SchoolClass.objects.get_or_create(
                        school=request.user.school,
                        name=name,
                        defaults={"year_level": year},
                    )
                    if was_new:
                        created += 1
                messages.success(request, f"Imported {created} new classes.")
                return redirect("accounts:classes")
        else:
            add_form = ClassQuickAddForm(request.POST)
            if add_form.is_valid():
                cls = add_form.save(commit=False)
                cls.school = request.user.school
                cls.save()
                messages.success(request, f"Added {cls}.")
                return redirect("accounts:classes")

    classes = SchoolClass.objects.filter(school=request.user.school)
    return render(
        request,
        "accounts/classes.html",
        {"classes": classes, "csv_form": csv_form, "add_form": add_form, "school": request.user.school},
    )


@login_required
def invites_manage(request: HttpRequest) -> HttpResponse:
    if not request.user.is_principal or not request.user.school_id:
        return redirect("home")

    form = InviteForm()
    if request.method == "POST":
        form = InviteForm(request.POST)
        if form.is_valid():
            invite = Invite.create_for(
                school=request.user.school,
                email=form.cleaned_data["email"],
                invited_by=request.user,
            )
            link = request.build_absolute_uri(
                reverse("accounts:invite_accept", args=[invite.token])
            )
            messages.success(request, f"Invite created. Link: {link}")
            return redirect("accounts:invites")

    invites = Invite.objects.filter(school=request.user.school).order_by("-created_at")
    return render(request, "accounts/invites.html", {"form": form, "invites": invites})


def invite_accept(request: HttpRequest, token: str) -> HttpResponse:
    """Public landing page for an invite link.

    If user is authenticated: bind them to the school. Otherwise nudge to sign up
    with the email pre-filled.
    """
    invite = get_object_or_404(Invite, token=token, accepted_at__isnull=True)

    if request.user.is_authenticated:
        invite.accept(request.user)
        messages.success(request, f"Joined {invite.school.name}.")
        return redirect("home")

    return render(
        request,
        "accounts/invite_accept.html",
        {"invite": invite},
    )
