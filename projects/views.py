from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from team_finder.utils import paginate_queryset

from .forms import ProjectForm
from .models import Project

PROJECTS_PER_PAGE = 12


def get_user_avatar_url(user):
    if user.avatar:
        return user.avatar.url

    return ""


def project_list(request):
    projects = Project.objects.select_related("owner").order_by("-created_at")
    paginator, page_obj = paginate_queryset(request, projects, PROJECTS_PER_PAGE)

    return render(
        request,
        "projects/project_list.html",
        {
            "projects": page_obj,
            "page_obj": page_obj,
            "paginator": paginator,
            "is_paginated": page_obj.has_other_pages(),
        },
    )


def project_detail(request, project_id):
    project = get_object_or_404(
        Project.objects.select_related("owner").prefetch_related("participants"),
        pk=project_id,
    )

    return render(
        request,
        "projects/project-details.html",
        {
            "project": project,
        },
    )


@login_required
def create_project(request):
    if request.method == "POST":
        form = ProjectForm(request.POST)

        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            project.participants.add(request.user)

            return redirect("projects:detail", project_id=project.id)
    else:
        form = ProjectForm()

    return render(
        request,
        "projects/create-project.html",
        {
            "form": form,
            "is_edit": False,
        },
    )


@login_required
def edit_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)

    if project.owner != request.user and not request.user.is_staff:
        return HttpResponseForbidden("Редактировать проект может только автор.")

    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)

        if form.is_valid():
            form.save()

            return redirect("projects:detail", project_id=project.id)
    else:
        form = ProjectForm(instance=project)

    return render(
        request,
        "projects/create-project.html",
        {
            "form": form,
            "is_edit": True,
            "project": project,
        },
    )


@login_required
@require_POST
def complete_project(request, project_id):
    project = Project.objects.filter(pk=project_id).first()

    if project is None:
        return JsonResponse(
            {
                "status": "error",
                "error": "Проект не найден.",
            },
            status=HTTPStatus.NOT_FOUND,
        )

    if project.owner != request.user and not request.user.is_staff:
        return JsonResponse(
            {
                "status": "error",
                "error": "Завершить проект может только автор.",
            },
            status=HTTPStatus.FORBIDDEN,
        )

    if project.status != Project.STATUS_OPEN:
        return JsonResponse(
            {
                "status": "error",
                "error": "Проект уже завершён.",
            },
            status=HTTPStatus.BAD_REQUEST,
        )

    project.status = Project.STATUS_CLOSED
    project.save(update_fields=["status"])

    return JsonResponse(
        {
            "status": "ok",
            "project_status": project.status,
        }
    )


@login_required
@require_POST
def toggle_participate(request, project_id):
    project = Project.objects.filter(pk=project_id).first()

    if project is None:
        return JsonResponse(
            {
                "status": "error",
                "error": "Проект не найден.",
            },
            status=HTTPStatus.NOT_FOUND,
        )

    if project.owner == request.user:
        project.participants.add(request.user)

        return JsonResponse(
            {
                "status": "ok",
                "participating": True,
                "participants_count": project.participants.count(),
                "message": "Автор проекта уже является участником.",
            }
        )

    if project.status == Project.STATUS_CLOSED:
        return JsonResponse(
            {
                "status": "error",
                "error": "Нельзя присоединиться к закрытому проекту.",
                "participants_count": project.participants.count(),
            },
            status=HTTPStatus.BAD_REQUEST,
        )

    participating = project.participants.filter(pk=request.user.pk).exists()

    if participating:
        project.participants.remove(request.user)
    else:
        project.participants.add(request.user)

    participating = not participating

    return JsonResponse(
        {
            "status": "ok",
            "participating": participating,
            "participants_count": project.participants.count(),
            "user": {
                "id": request.user.id,
                "name": request.user.name,
                "surname": request.user.surname,
                "avatar_url": get_user_avatar_url(request.user),
                "profile_url": reverse(
                    "users:detail",
                    kwargs={
                        "user_id": request.user.id,
                    },
                ),
            },
        }
    )
