from django.urls import path
from .views import (
    set_cookie_view,
    get_cookie_view,
    set_session_vew,
    get_session_vew,
    MyLogoutVIew,
    AboutMeView,
    RegisterView,
    FoorBarView,
    UpdateAboutMeView,
    UsersListView,
    UsersDetailView,
)
from django.contrib.auth.views import LoginView

app_name = "myauth"
urlpatterns = [
    # redirect_authenticated_user=True - если юзер успешно авторизовался,
    # то идем на стр админки, не даем вернуться к форме аутентификации заново
    path(
        "login/",
        LoginView.as_view(
            template_name="myauth/login.html", redirect_authenticated_user=True
        ),
        name="login",
    ),
    path("cookie/get/", get_cookie_view, name="cookie-get"),
    path("cookie/set/", set_cookie_view, name="cookie-set"),
    path("session/set/", set_session_vew, name="session-set"),
    path("session/get/", get_session_vew, name="session-get"),
    path("logout/", MyLogoutVIew.as_view(), name="logout"),
    path("about-me/", AboutMeView.as_view(), name="about-me"),
    path("about-me/<int:pk>/update", UpdateAboutMeView.as_view(), name="update-about-me"),
    path("register/", RegisterView.as_view(), name="register"),
    path("foo-bar/", FoorBarView.as_view(), name="foo-bar"),
    path("users/", UsersListView.as_view(), name="users-list"),
    path("user-details/<int:pk>", UsersDetailView.as_view(), name="user-details"),
]
