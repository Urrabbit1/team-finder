from django.urls import path

from . import views

app_name = "projects"

urlpatterns = [
    path("list/", views.projects_list, name="projects_list"),
    path("create-project/", views.create_project, name="create_project"),
    path("<int:pk>/", views.project_detail, name="project_detail"),
    path("<int:pk>/edit/", views.edit_project, name="edit_project"),
    path("<int:pk>/complete/", views.complete_project,
         name="complete_project"),
    path(
        "<int:pk>/toggle-participate/",
        views.toggle_participate,
        name="toggle_participate",
    ),
    path("skills/", views.skills_autocomplete,
         name="project_skills_autocomplete"),
    path("<int:pk>/skills/add/", views.add_project_skill,
         name="add_project_skill"),
    path(
        "<int:pk>/skills/<int:skill_id>/remove/",
        views.remove_project_skill,
        name="remove_project_skill",
    ),
]
