from django.urls import path

from . import views

app_name = 'users'

urlpatterns = [
    path("list/", views.users_list, name="users_list"),
    path("register/", views.register_user, name="register"),
    path("login/", views.login_user, name="login"),
    path("logout/", views.logout_user, name="logout"),
    path("edit-profile/", views.edit_profile, name="edit_profile"),
    path("change-password/", views.change_password, name="change_password"),
    path("skills/", views.skills_search, name="user_skills_autocomplete"),
    path("<int:pk>/", views.user_profile, name="profile"),
    path("<int:pk>/skills/add/", views.add_user_skill, name="add_user_skill"),
    path("<int:pk>/skills/<int:skill_id>/remove/", views.remove_user_skill,
         name="remove_user_skill"),
]
