from __future__ import annotations
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.views.decorators.http import require_http_methods

from .models import TrackerItem
from .forms import AddItemForm, CustomUserCreationForm
from .utils import iso_week_key
from django.utils import timezone


# ---------- Auth ----------

@require_http_methods(["GET", "POST"])
def register_view(request):
    print("here##############")
    if request.user.is_authenticated:
        return redirect("home")

    form = CustomUserCreationForm(request.POST or None) 
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome! Account created.")
        return redirect("home")
    return render(request, "register.html", {"form": form})


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, "Logged in")
        return redirect("home")
    return render(request, "login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("login")


# ---------- Tracker ----------

def home(request):
    today = timezone.now().date()
    week = iso_week_key()

    if request.user.is_authenticated:
        items_qs = (
            TrackerItem.objects
            .filter(user=request.user, week_key=week)
            .order_by("-created_at")
        )
        items = {str(i.id): {"name": i.name, "goal": i.goal, "count": i.count} for i in items_qs}

        with_goals = [i for i in items_qs if (i.goal or 0) > 0]
        avg_progress = round(100 * sum(min(1.0, i.count / i.goal) for i in with_goals) / len(with_goals), 1) if with_goals else None

        return render(request, "home.html", {
            "today": today,
            "week_key": week,
            "items": items,
            "add_form": AddItemForm(),
            "avg_progress": avg_progress,
            "auth_mode": None,  # logged in
        })
    else:
        # choose which form to show via ?show=register or ?show=login (default)
        auth_mode = request.GET.get("show", "login")
        login_form = AuthenticationForm(request, data=None)
        register_form = UserCreationForm()
        return render(request, "home.html", {
            "today": today,
            "week_key": week,
            "auth_mode": auth_mode,
            "login_form": login_form,
            "register_form": register_form,
        })
@require_http_methods(["POST"])
@login_required
def add_item(request):
    form = AddItemForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Please provide a name (and valid goal if set)")
        return redirect("home")

    week = iso_week_key()
    name = form.cleaned_data["name"].strip()
    goal = form.cleaned_data.get("goal") or None

    # Prevent duplicates by name per week (optional)
    TrackerItem.objects.get_or_create(
        user=request.user, week_key=week, name=name,
        defaults={"goal": goal, "count": 0},
    )
    return redirect("home")


@login_required
def increment_item(request, item_id: str):
    item = get_object_or_404(
        TrackerItem, id=item_id, user=request.user, week_key=iso_week_key()
    )
    item.count += 1
    item.save(update_fields=["count"])
    return redirect("home")


@login_required
def decrement_item(request, item_id: str):
    item = get_object_or_404(
        TrackerItem, id=item_id, user=request.user, week_key=iso_week_key()
    )
    if item.count > 0:
        item.count -= 1
        item.save(update_fields=["count"])
    return redirect("home")


@require_http_methods(["POST"])
@login_required
def delete_item(request, item_id: str):
    item = get_object_or_404(
        TrackerItem, id=item_id, user=request.user, week_key=iso_week_key()
    )
    item.delete()
    return redirect("home")


@login_required
def weeks_list(request):
    """
    Show distinct week_keys for the current user, newest first.
    """
    weeks = (
        TrackerItem.objects.filter(user=request.user)
        .values_list("week_key", flat=True)
        .distinct()
    )
    # Sort by year-week descending
    def sort_key(w):
        y, wnum = w.split("-W")
        return (int(y), int(wnum))
    weeks = sorted(weeks, key=sort_key, reverse=True)

    return render(request, "weeks.html", {
        "weeks": weeks,
        "current_week": iso_week_key(),
    })


@login_required
def week_detail(request, week_key: str):
    """
    Read-only view of a specific week's items.
    """
    items_qs = (
        TrackerItem.objects
        .filter(user=request.user, week_key=week_key)
        .order_by("-created_at")
    )
    items = [
        {"name": i.name, "goal": i.goal, "count": i.count}
        for i in items_qs
    ]

    # Average progress for that week (same logic as home)
    with_goals = [i for i in items_qs if (i.goal or 0) > 0]
    avg_progress = (
        round(100 * sum(min(1.0, i.count / i.goal) for i in with_goals) / len(with_goals), 1)
        if with_goals else None
    )

    return render(request, "week_detail.html", {
        "week_key": week_key,
        "items": items,
        "avg_progress": avg_progress,
    })