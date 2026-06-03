from http import HTTPStatus
from urllib.parse import urlencode

from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from team_finder.utils import get_request_data, paginate_queryset

from .forms import EditProfileForm, LoginForm, RegisterForm, UserPasswordChangeForm
from .models import Skill, User

USERS_PER_PAGE = 12
SKILLS_SUGGEST_LIMIT = 10


def register_view(request):
    if request.user.is_authenticated:
        return redirect("projects:list")

    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            return redirect("projects:list")
    else:
        form = RegisterForm()

    return render(
        request,
        "users/register.html",
        {
            "form": form,
        },
    )


def login_view(request):
    if request.user.is_authenticated:
        return redirect("projects:list")

    if request.method == "POST":
        form = LoginForm(request, request.POST)

        if form.is_valid():
            login(request, form.get_user())

            return redirect("projects:list")
    else:
        form = LoginForm(request)

    return render(
        request,
        "users/login.html",
        {
            "form": form,
        },
    )


def logout_view(request):
    logout(request)

    return redirect("projects:list")


def user_detail(request, user_id):
    profile_user = get_object_or_404(User, pk=user_id)

    return render(
        request,
        "users/user-details.html",
        {
            "user": profile_user,
            "profile_user": profile_user,
        },
    )


@login_required
def edit_profile(request):
    if request.method == "POST":
        form = EditProfileForm(
            request.POST,
            request.FILES,
            instance=request.user,
        )

        if form.is_valid():
            form.save()

            return redirect("users:detail", user_id=request.user.id)
    else:
        form = EditProfileForm(instance=request.user)

    return render(
        request,
        "users/edit_profile.html",
        {
            "form": form,
            "from": form,
            "user": request.user,
        },
    )


@login_required
def change_password(request):
    if request.method == "POST":
        form = UserPasswordChangeForm(
            user=request.user,
            data=request.POST,
        )

        if form.is_valid():
            form.save()
            update_session_auth_hash(request, form.user)

            return redirect("users:detail", user_id=request.user.id)
    else:
        form = UserPasswordChangeForm(user=request.user)

    return render(
        request,
        "users/change_password.html",
        {
            "form": form,
            "from": form,
        },
    )


def users_list(request):
    participants = User.objects.filter(is_active=True).order_by("id")
    active_skill = request.GET.get("skill")
    all_skills = Skill.objects.all().order_by("name")

    if active_skill:
        participants = participants.filter(skills__name=active_skill).distinct()

    paginator, page_obj = paginate_queryset(request, participants, USERS_PER_PAGE)

    query_prefix = ""

    if active_skill:
        query_prefix = urlencode({"skill": active_skill}) + "&"

    return render(
        request,
        "users/participants.html",
        {
            "participants": page_obj,
            "page_obj": page_obj,
            "paginator": paginator,
            "is_paginated": page_obj.has_other_pages(),
            "all_skills": all_skills,
            "active_skill": active_skill,
            "query_prefix": query_prefix,
        },
    )


@require_GET
def skills_suggest(request):
    query = request.GET.get("q", "").strip()
    skills = Skill.objects.filter(name__istartswith=query).order_by("name")[
        :SKILLS_SUGGEST_LIMIT
    ]

    return JsonResponse(
        [
            {
                "id": skill.id,
                "name": skill.name,
            }
            for skill in skills
        ],
        safe=False,
    )


@login_required
@require_POST
def add_skill(request, user_id):
    profile_user = User.objects.filter(pk=user_id).first()

    if profile_user is None:
        return JsonResponse(
            {
                "status": "error",
                "error": "Пользователь не найден.",
            },
            status=HTTPStatus.NOT_FOUND,
        )

    if profile_user != request.user:
        return JsonResponse(
            {
                "status": "error",
                "error": "Недостаточно прав.",
            },
            status=HTTPStatus.FORBIDDEN,
        )

    data = get_request_data(request)
    skill_id = data.get("skill_id")
    name = str(data.get("name", "")).strip()
    created = False

    if skill_id:
        skill = Skill.objects.filter(pk=skill_id).first()

        if skill is None:
            return JsonResponse(
                {
                    "status": "error",
                    "error": "Навык не найден.",
                },
                status=HTTPStatus.NOT_FOUND,
            )
    elif name:
        skill = Skill.objects.filter(name__iexact=name).first()

        if skill is None:
            skill = Skill.objects.create(name=name)
            created = True
    else:
        return JsonResponse(
            {
                "status": "error",
                "error": "Передайте skill_id или name.",
            },
            status=HTTPStatus.BAD_REQUEST,
        )

    already_has_skill = profile_user.skills.filter(pk=skill.pk).exists()
    profile_user.skills.add(skill)

    return JsonResponse(
        {
            "status": "ok",
            "skill_id": skill.id,
            "name": skill.name,
            "created": created,
            "added": not already_has_skill,
            "remove_url": f"/users/{profile_user.id}/skills/{skill.id}/remove/",
        }
    )


@login_required
@require_POST
def remove_skill(request, user_id, skill_id):
    profile_user = User.objects.filter(pk=user_id).first()

    if profile_user is None:
        return JsonResponse(
            {
                "status": "error",
                "error": "Пользователь не найден.",
            },
            status=HTTPStatus.NOT_FOUND,
        )

    if profile_user != request.user:
        return JsonResponse(
            {
                "status": "error",
                "error": "Недостаточно прав.",
            },
            status=HTTPStatus.FORBIDDEN,
        )

    skill = Skill.objects.filter(pk=skill_id).first()

    if skill is None:
        return JsonResponse(
            {
                "status": "error",
                "error": "Навык не найден.",
            },
            status=HTTPStatus.NOT_FOUND,
        )

    if not profile_user.skills.filter(pk=skill.pk).exists():
        return JsonResponse(
            {
                "status": "error",
                "error": "У пользователя нет такого навыка.",
            },
            status=HTTPStatus.BAD_REQUEST,
        )

    profile_user.skills.remove(skill)

    return JsonResponse(
        {
            "status": "ok",
            "removed": True,
            "skill_id": skill.id,
        }
    )
