from http import HTTPStatus

from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from team_finder.utils import parse_payload, paginate, AUTOCOMPLETE_LIMIT

from .forms import UserEditForm, UserLoginForm, UserRegistrationForm
from .models import Skill, User


def users_list(request):
    queryset = User.objects.all().prefetch_related("skills").order_by("-id")

    skill_name = request.GET.get("skill")
    active_skill = None

    if skill_name:
        queryset = queryset.filter(skills__name=skill_name)
        try:
            active_skill = Skill.objects.get(name=skill_name)
        except Skill.DoesNotExist:
            active_skill = None

    all_skills = Skill.objects.all()

    page_obj = paginate(queryset, request)

    query_prefix = ""
    if skill_name:
        query_prefix = f"skill={skill_name}&"

    context = {
        "page_obj": page_obj,
        "all_skills": all_skills,
        "active_skill": active_skill,
        "query_prefix": query_prefix,
    }

    return render(request, "users/participants.html", context)


def user_profile(request, pk):
    profile_user = get_object_or_404(
        User.objects.prefetch_related("skills", "owned_proj"
                                      "ects__participants"),
        pk=pk
    )
    return render(request, 'users/user-details.html', {'user': profile_user})


@login_required
def edit_profile(request):
    user_obj = request.user

    if request.method == 'POST':
        form = UserEditForm(request.POST, request.FILES, instance=user_obj)
        if form.is_valid():
            form.save()
            return redirect('users:profile', pk=user_obj.id)
    else:
        form = UserEditForm(instance=user_obj)

    return render(request, 'users/edit_profile.html',
                  {'form': form, 'user_profile': user_obj})


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            return redirect('users:profile', pk=request.user.id)
    else:
        form = PasswordChangeForm(user=request.user)

    return render(request, 'users/change_password.html', {'form': form})


def register_user(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('users:login')
    else:
        form = UserRegistrationForm()

    return render(request, 'users/register.html', {'form': form})


def login_user(request):
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('projects:projects_list')
    else:
        form = UserLoginForm()

    return render(request, 'users/login.html', {'form': form})


def logout_user(request):
    logout(request)
    return redirect('projects:projects_list')


def skills_search(request):
    query = request.GET.get('q', '').strip()
    if query:
        skills = Skill.objects.filter(
            name__istartswith=query
        ).order_by('name')[:AUTOCOMPLETE_LIMIT]
        data = [{'id': skill.id, 'name': skill.name} for skill in skills]
    else:
        data = []
    return JsonResponse(data, safe=False)


@require_POST
@login_required
def add_user_skill(request, pk):
    if request.user.id != pk:
        return JsonResponse(
            {'error': 'Доступ запрещен'},
            status=HTTPStatus.FORBIDDEN
        )

    data = parse_payload(request)
    skill_id = data.get('skill_id')
    name = (data.get('name') or '').strip()

    if not skill_id and not name:
        return JsonResponse(
            {'error': 'Не переданы данные навыка'},
            status=HTTPStatus.BAD_REQUEST
        )

    user = User.objects.filter(pk=pk).first()
    if user is None:
        return JsonResponse(
            {'error': 'Пользователь не найден'},
            status=HTTPStatus.NOT_FOUND
        )

    skill = None
    created = False

    if skill_id:
        skill = Skill.objects.filter(pk=skill_id).first()
        if skill is None:
            return JsonResponse(
                {'error': 'Навык не найден'},
                status=HTTPStatus.NOT_FOUND
            )
    elif name:
        skill, created = Skill.objects.get_or_create(
            name__iexact=name, defaults={'name': name}
        )

    added = False
    if skill and not user.skills.filter(pk=skill.pk).exists():
        user.skills.add(skill)
        added = True

    return JsonResponse({
        'skill_id': skill.pk if skill else None,
        'id': skill.pk if skill else None,
        'name': skill.name if skill else '',
        'created': created,
        'added': added,
        'status': 'ok'
    })


@require_POST
@login_required
def remove_user_skill(request, pk, skill_id):
    if request.user.id != pk:
        return JsonResponse(
            {'error': 'Доступ запрещен'},
            status=HTTPStatus.FORBIDDEN
        )

    user = User.objects.filter(pk=pk).first()
    if user is None:
        return JsonResponse(
            {'error': 'Пользователь не найден'},
            status=HTTPStatus.NOT_FOUND
        )

    skill = Skill.objects.filter(pk=skill_id).first()
    if skill is None:
        return JsonResponse(
            {'error': 'Навык не найден'},
            status=HTTPStatus.NOT_FOUND
        )

    user.skills.remove(skill)

    return JsonResponse({'status': 'ok'})
