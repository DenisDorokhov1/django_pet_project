from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.views import LogoutView
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import (
    login_required,
    permission_required,
    user_passes_test,
)
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpRequest, HttpResponse, JsonResponse, Http404
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    TemplateView,
    CreateView,
    DetailView,
    UpdateView,
    ListView,
)
from django.views import View
from .models import Profile


class AboutMeView(TemplateView):
    template_name = "myauth/about-me.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            # проверяем, есть ли профиль, если нет — джанго создает пустой для этого юзера
            profile, created = Profile.objects.get_or_create(user=self.request.user)
            context["profile"] = profile
        return context


class UpdateAboutMeView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Profile
    fields = ("avatar",)
    template_name = "myauth/update-about-me.html"


    def test_func(self):
        """Проверка безопасности. 
        Должна вернуть True, если доступ разрешен.
        Наслденик от UserPassesTestMixin
        """
        # Получаем профиль, который пытаются отредактировать
        profile_to_update = self.get_object()

        # текущий залогиненный юзер — это владелец профиля?
        is_owner = self.request.user == profile_to_update.user

        # текущий юзер - стафф?
        is_staff = self.request.user.is_staff

        # Разрешаем доступ, если выполняется хотя бы одно из условий
        return is_owner or is_staff

    def get_success_url(self):
        # Если этот профиль принадлежит тому, кто сейчас залогинен
        if self.object.user == self.request.user:
            # Отправляем его на чистую страницу "about-me"
            return reverse("myauth:about-me")
        elif self.request.user.is_staff:
            # Если это админ, отправляем его на детали этого профиля
            return reverse("myauth:user-details", kwargs={"pk": self.object.pk})
        else:
            raise Http404("Page not found")


class UsersListView(ListView):
    template_name = "myauth/users-list.html"
    queryset = Profile.objects.select_related("user").all()
    context_object_name = "profiles"


class UsersDetailView(DetailView):
    template_name = "myauth/user-details.html"
    queryset = Profile.objects.select_related("user").all()
    context_object_name = "profile"



class RegisterView(CreateView):
    # UserCreationForm - внутри этой формы будет проходить валидация данных
    form_class = UserCreationForm
    template_name = "myauth/register.html"
    success_url = reverse_lazy("myauth:about-me")

    def form_valid(self, form):
        "Если форма валинда, то аутентифицируемся по этому пользователю"
        "и возвращаемся на его страницу about-me"
        response = super().form_valid(form)
        # Сразу создаем профиль у пользователя
        Profile.objects.create(user=self.object)
        username = form.cleaned_data.get("username")
        password = form.cleaned_data.get("password1")
        user = authenticate(self.request, username=username, password=password)

        login(self.request, user)
        return response


class MyLogoutVIew(LogoutView):
    "Выход из юзера, но в качестве класса"

    next_page = reverse_lazy("myauth:login")


# user_passes_test - если юзер - суперюзер, то будет доступ
# если нет, то будет бесконечный цикл и ошибка
@user_passes_test(lambda u: u.is_superuser)
def set_cookie_view(request: HttpRequest) -> HttpResponse:
    "Записать куки, как только юзер заходит на страницу"
    response = HttpResponse("Cookie set")
    response.set_cookie("fizz", "buzz", max_age=3600)
    # fizz - имя куки, buzz - значение куки(может быть любое строчное)
    return response


def get_cookie_view(request: HttpRequest) -> HttpResponse:
    "Поулчаем куки при заходе юзера на страницу"
    value = request.COOKIES.get("fizz", "default value")
    return HttpResponse(f"Cookie value: {value!r}")


# нужно разрешение - myauth.view_profile, если его нет, то ош 403 - raise_exception=True
@permission_required("myauth.view_profile", raise_exception=True)
def set_session_vew(request: HttpRequest) -> HttpResponse:
    "Создание сессии"
    request.session["foobar"] = "spamaggs"
    return HttpResponse("Session set!")


@login_required
def get_session_vew(request: HttpRequest) -> HttpResponse:
    "Чтение сессий"
    value = request.session.get("foobar", "default")
    return HttpResponse(f"Session value: {value!r}")


class FoorBarView(View):
    def get(self, response: HttpRequest) -> JsonResponse:
        return JsonResponse({"foo": "bar", "spam": "eggs"})
