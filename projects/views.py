from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from users.models import Skill
from team_finder.utils import parse_payload

from .forms import ProjectForm
from .models import Project, OPEN, CLOSED

PROJECTS_PER_PAGE = 12
SKILLS_AUTOCOMPLETE_LIMIT = 10


def _paginate(queryset, request, per_page=PROJECTS_PER_PAGE):
    """Возвращает объект страницы для пагинации."""
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get("page")
    return paginator.get_page(page_number)


def projects_list(request):
    queryset = (
        Project.objects.select_related("owner")
        .prefetch_related("participants")
        .order_by("-created_at")
    )
    page_obj = _paginate(queryset, request)
    return render(
        request,
        "projects/project_list.html",
        {"page_obj": page_obj}
    )


def project_detail(request, pk):
    project = get_object_or_404(
        Project.objects.select_related("owner").prefetch_related(
            "participants",
            "skills",
        ),
        pk=pk,
    )
    return render(request, "projects/project-details.html",
                  {"project": project})


@login_required
def create_project(request):
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            project.participants.add(request.user)
            return redirect("projects:project_detail", pk=project.pk)
    else:
        form = ProjectForm(initial={"status": OPEN})

    return render(
        request,
        "projects/create-project.html",
        {"form": form, "is_edit": False},
    )


@login_required
def edit_project(request, pk):
    project = get_object_or_404(Project, pk=pk)

    if project.owner != request.user:
        return redirect("projects:project_detail", pk=project.pk)

    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            return redirect("projects:project_detail", pk=project.pk)
    else:
        form = ProjectForm(instance=project)

    return render(
        request,
        "projects/create-project.html",
        {"form": form, "is_edit": True, "project": project},
    )


@require_POST
@login_required
def complete_project(request, pk):
    project = Project.objects.filter(pk=pk).first()
    if project is None:
        return JsonResponse(
            {"error": "Проект не найден"},
            status=HTTPStatus.NOT_FOUND
        )

    if project.owner != request.user:
        return JsonResponse(
            {"error": "Доступ запрещен"},
            status=HTTPStatus.FORBIDDEN
        )

    if project.status != OPEN:
        return JsonResponse(
            {"error": "Проект уже закрыт"},
            status=HTTPStatus.BAD_REQUEST
        )

    project.status = CLOSED
    project.save(update_fields=["status"])

    return JsonResponse(
        {"status": "ok", "project_status": CLOSED}
    )


@require_POST
@login_required
def toggle_participate(request, pk):
    project = Project.objects.filter(pk=pk).first()
    if project is None:
        return JsonResponse(
            {"error": "Проект не найден"},
            status=HTTPStatus.NOT_FOUND
        )

    if project.owner == request.user:
        return JsonResponse(
            {"error": "Автор проекта уже является участником"},
            status=HTTPStatus.BAD_REQUEST,
        )

    if project.status != OPEN:
        return JsonResponse(
            {"error": "Проект закрыт"},
            status=HTTPStatus.BAD_REQUEST
        )

    if project.participants.filter(pk=request.user.pk).exists():
        project.participants.remove(request.user)
        is_participant = False
    else:
        project.participants.add(request.user)
        is_participant = True

    return JsonResponse(
        {"status": "ok", "participant": is_participant}
    )


@require_GET
def skills_autocomplete(request):
    query = request.GET.get("q", "").strip()
    if not query:
        return JsonResponse([], safe=False)

    skills = Skill.objects.filter(
        name__istartswith=query
    ).order_by("name").values("id", "name")[:SKILLS_AUTOCOMPLETE_LIMIT]
    return JsonResponse(list(skills), safe=False)


@require_POST
@login_required
def add_project_skill(request, pk):
    project = Project.objects.filter(pk=pk).first()
    if project is None:
        return JsonResponse(
            {"error": "Проект не найден"},
            status=HTTPStatus.NOT_FOUND
        )

    if project.owner != request.user:
        return JsonResponse(
            {"error": "Доступ запрещен"},
            status=HTTPStatus.FORBIDDEN
        )

    data = parse_payload(request)
    skill_id = data.get("skill_id")
    name = (data.get("name") or "").strip()

    skill = None
    created = False

    if skill_id:
        skill = Skill.objects.filter(pk=skill_id).first()
        if skill is None:
            return JsonResponse(
                {"error": "Навык не найден"},
                status=HTTPStatus.NOT_FOUND
            )
    elif name:
        skill, created = Skill.objects.get_or_create(name=name)
    else:
        return JsonResponse(
            {"error": "Не переданы данные навыка"},
            status=HTTPStatus.BAD_REQUEST
        )

    added = False
    if not project.skills.filter(pk=skill.pk).exists():
        project.skills.add(skill)
        added = True

    return JsonResponse(
        {
            "skill_id": skill.pk,
            "id": skill.pk,
            "name": skill.name,
            "created": created,
            "added": added,
        }
    )


@require_POST
@login_required
def remove_project_skill(request, pk, skill_id):
    project = Project.objects.filter(pk=pk).first()
    if project is None:
        return JsonResponse(
            {"error": "Проект не найден"},
            status=HTTPStatus.NOT_FOUND
        )

    if project.owner != request.user:
        return JsonResponse(
            {"error": "Доступ запрещен"},
            status=HTTPStatus.FORBIDDEN
        )

    skill = Skill.objects.filter(pk=skill_id).first()
    if skill is None:
        return JsonResponse(
            {"error": "Навык не найден"},
            status=HTTPStatus.NOT_FOUND
        )

    if not project.skills.filter(pk=skill.pk).exists():
        return JsonResponse(
            {"error": "Навык не привязан к проекту"},
            status=HTTPStatus.BAD_REQUEST
        )

    project.skills.remove(skill)
    return JsonResponse({"status": "ok", "removed": True})
