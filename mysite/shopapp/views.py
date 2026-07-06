"""Различные наборы представлений.

View образы интернет-магазина: по товарам и заказам.
"""

from csv import DictWriter
from django.shortcuts import render, redirect
from django.urls import reverse, reverse_lazy
from django.contrib.auth.decorators import user_passes_test
from django.contrib.syndication.views import Feed
from django.utils.decorators import method_decorator
from django.http import HttpResponse, HttpRequest, HttpResponseRedirect, JsonResponse
from django.contrib.auth.models import Group
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.views import View
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from timeit import default_timer
from .models import Product, Order, ProductImage
from .forms import ProductForm, GroupForm
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser
from rest_framework.decorators import action
from rest_framework.viewsets import ModelViewSet
from rest_framework.request import Request
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .serializers import ProductSerializer, OrderSerializer

from drf_spectacular.utils import extend_schema, OpenApiResponse

from .common import save_csv_products


@extend_schema(description="Product views CRUD")
class ProductViewSet(ModelViewSet):
    """
    Набор представлений для действий Product
    Полный CRUD для сущностей товара
    """

    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [SearchFilter, DjangoFilterBackend, OrderingFilter]
    search_fields = ["name", "description"]
    filterset_fields = [
        "name",
        "description",
        "price",
        "discount",
        "archived",
    ]

    ordering_fields = [
        "name",
        "price",
        "discount",
    ]

    @action(methods=["get"], detail=False)
    def download_csv(self, request: Request):
        "Метод по скачиванию csv файла с данными о всех продуктах"
        response = HttpResponse(content_type="text/csv")
        filename = "products-export.csv"
        response["Content-Disposition"] = f"attachment; filename={filename}"
        queryset = self.filter_queryset(self.get_queryset())
        fields = [
            "name",
            "description",
            "price",
            "discount",
        ]
        queryset = queryset.only(*fields)
        writer = DictWriter(response, fieldnames=fields)
        writer.writeheader()

        for product in queryset:
            writer.writerow({field: getattr(product, field) for field in fields})

        return response

    @action(
        methods=["post"],
        detail=False,
        parser_classes=[
            MultiPartParser,
        ],
    )
    def upload_csv(self, request):
        "Метод по загрузке файлов, чтобы эти данные потом добавить в БД"
        products = save_csv_products(
            request.FILES["file"].file, encoding=request.encoding
        )
        serilaizer = self.get_serializer(products, many=True)
        return Response(serilaizer.data)

    @extend_schema(
        summary="Get one product by ID",
        description="Retrives **product**",
        responses={
            404: OpenApiResponse(description="Empty response, product by id not found"),
            200: ProductSerializer,
        },
    )
    def retrieve(self, *args, **kwargs):
        return super().retrieve(*args, **kwargs)


class OrderViewSet(ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    filter_backends = [SearchFilter, DjangoFilterBackend, OrderingFilter]
    search_fields = ["delivery_address"]
    filterset_fields = ["delivery_address", "created_at"]
    ordering_fields = ["created_at"]


def is_staff_check(user):
    "Проверка, является ли юзер членом стаффа"
    return user.is_staff


class ShopIndexView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        products = [
            {"name": "Laptop", "price": 1999},
            {"name": "Desktop", "price": 2999},
            {"name": "TV", "price": 999},
        ]
        context = {"time_running": default_timer(), "products": products}
        return render(request, "shopapp/shop-index.html", context=context)


class GroupsListView(View):
    """Класс, с помощью которого реализованы гет и пост запросы по работе с группами"""

    def get(self, request: HttpRequest) -> HttpResponse:
        context = {
            "form": GroupForm(),
            "groups": Group.objects.prefetch_related("permissions").all(),
        }
        return render(request, "shopapp/groups-list.html", context=context)

    def post(self, request: HttpRequest) -> HttpResponse:
        form = GroupForm(request.POST)
        if form.is_valid():
            form.save()
        return redirect(request.path)


class ProductsDetailesView(DetailView):
    template_name = "shopapp/product-details.html"
    # model = Product
    queryset = Product.objects.prefetch_related("images")
    context_object_name = "product"


class ProductsListView(ListView):
    # ListView - быстрее выводит список, чем TemplateView
    template_name = "shopapp/products-list.html"
    model = Product
    context_object_name = "products"
    queryset = Product.objects.filter(archived=False)


# class ProductsListView(TemplateView):
#     """Шаблон для возвращения страницы со списком продуктов"""
#     template_name = "shopapp/products-list.html"

#     def get_context_data(self, **kwargs):
#         context = super().get_context_data(**kwargs)
#         context["products"] = Product.objects.all()
#         return context


class ProductCreateView(CreateView):
    "Класс создания продукта, по-сути замена тому, что писал раннее в forms.py"

    # def test_func(self):
    #     "Если пользователь - суперюзер, то ему можно смотреть эту страницу"
    # Чтоб работало, надо наследовать класс UserPassesTestMixin
    #     return self.request.user.is_superuser

    model = Product
    # fields = "name", "price", "description", "discount", "preview"
    # permission_required = "shopapp.add_product"
    # поля также можно задавать через то, что указано в forms.py
    form_class = ProductForm
    success_url = reverse_lazy("shopapp:products_list")

    def form_valid(self, form):
        # Присваиваем текущего авторизованного пользователя полю created_by
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class ProductUpdateView(UpdateView):
    "Класс, чтобы обновлять инфу у конкретного продукта"

    model = Product
    # fields = "name", "price", "description", "discount", "preview"
    form_class = ProductForm
    template_name = "shopapp/product-update-form.html"

    def get_success_url(self):
        return reverse(
            "shopapp:product_details",
            # object - тот объект, который обновляется
            kwargs={"pk": self.object.pk},
        )

    def form_valid(self, form):
        # если форма валидна, то добавляем в БД все фотки к продукту
        response = super().form_valid(form)
        for i_img in form.files.getlist("images"):
            ProductImage.objects.create(
                product=self.object,
                image=i_img,
            )
        return response


class ProductDeleteView(DeleteView):
    model = Product
    success_url = reverse_lazy("shopapp:products_list")

    def form_valid(self, form):
        "Архивируем продукт, но не удаляем его полностью"
        # success_url = self.get_success_url()
        self.object.archived = True
        self.object.save()
        return HttpResponseRedirect(self.get_success_url())


class ProductUnarchiveView(DeleteView):
    "Разархивируем продукт"

    model = Product
    success_url = reverse_lazy("shopapp:products_list")
    template_name = "shopapp/product-unarchive.html"

    def form_valid(self, form):
        self.object.archived = False
        self.object.save()
        return HttpResponseRedirect(self.get_success_url())


class OrdersListView(LoginRequiredMixin, ListView):
    # LoginRequiredMixin - нужна аутентификация, чтобы зайти на страницу
    # я переименовал файл с tamplate в order_list, но можно оставить и начальное имя и передать его через
    # template_name = "shopapp/orders-list.html"
    queryset = Order.objects.select_related("user").prefetch_related("products")
    context_object_name = "orders"


class OrderDetailView(PermissionRequiredMixin, DetailView):
    # permission_required - какой тип разрешения нужен, чтобы видеть детали заказа
    permission_required = "shopapp.view_order"
    # DetailView и остальные Class-Based Views всегда записывает все, что у него есть
    # под универсальным именем object. Можно еще передать другое имя с context_object_name,
    # но все-равно object тоже будет создан
    queryset = Order.objects.select_related("user").prefetch_related("products")
    # context_object_name = "order"


class OrderUpdateView(UpdateView):
    "Класс, чтобы обновлять инфу у конкретного заказа"

    model = Order
    template_name = "shopapp/order-update-form.html"
    fields = "user", "delivery_address", "discount_code", "products"

    def get_success_url(self):
        return reverse(
            "shopapp:order_details",
            kwargs={"pk": self.object.pk},
        )


class OrderDeleteView(LoginRequiredMixin, DeleteView):
    "Удалить заказ"

    model = Order
    success_url = reverse_lazy("shopapp:orders_list")

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class OrderCreateView(LoginRequiredMixin, CreateView):
    "Создание заказа"

    model = Order
    template_name = "shopapp/order-create-form.html"
    fields = "user", "delivery_address", "discount_code", "products"
    success_url = reverse_lazy("shopapp:orders_list")


class ProductsDataExportView(View):
    def get(self, request: HttpRequest) -> JsonResponse:
        products = Product.objects.order_by("pk").all()
        products_data = [
            {
                "pk": product.pk,
                "name": product.name,
                "price": product.price,
                "archived": product.archived,
            }
            for product in products
        ]
        return JsonResponse({"products": products_data})


class OrdersDataExportView(View):
    @method_decorator(user_passes_test(is_staff_check))
    def get(self, request: HttpRequest) -> JsonResponse:
        orders = Order.objects.order_by("pk").all()
        orders_data = [
            {
                "pk": order.pk,
                "delivery_address": order.delivery_address,
                "discount_code": order.discount_code,
                "user_id": order.user_id,
                "products_id": [product.pk for product in order.products.all()],
            }
            for order in orders
        ]
        return JsonResponse({"orders": orders_data})


class LatestProductsFeed(Feed):
    "Через RSS позволяет смотреть ленту со всеми продуктами, словно лента новостей"

    title = "Products (latest)"
    description = "Updates on changes and additions to products in DB"
    link = reverse_lazy("shopapp:products_list")

    def items(self):
        return Product.objects.filter(archived__isnull=False).order_by("-created_at")[
            :5
        ]

    def item_title(self, item: Product):
        return item.name

    def item_description(self, item: Product):
        return item.description
