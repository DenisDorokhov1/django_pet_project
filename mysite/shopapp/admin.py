from django.contrib import admin
from django.urls import path

from .common import save_csv_products, save_csv_orders
from .models import Product, Order, ProductImage
from django.http import HttpRequest, HttpResponse
from django.db.models import QuerySet
from django.shortcuts import redirect, render
from .admin_mixins import ExportAsCSVMixin
from .forms import CSVImportForm


class OrderInline(admin.TabularInline):
    # связь продуктов и заказов, в которых они есть
    # определялись до этого в models.py в Order через
    # products = models.ManyToManyField(Product, related_name="orders")
    model = Product.orders.through


class ProductInline(admin.StackedInline):
    model = ProductImage


@admin.action(description="Archive products")
def mark_archived(
    modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet
):
    """В списке action появится метод для архивирования продуктов"""
    queryset.update(archived=True)


@admin.action(description="Unarchive products")
def mark_unarchived(
    modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet
):
    """В списке action появится метод для разархивирования продуктов"""
    queryset.update(archived=False)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin, ExportAsCSVMixin):
    change_list_template = "shopapp/products-changelist.html"
    actions = [mark_archived, mark_unarchived, "export_csv"]
    inlines = [OrderInline, ProductInline]
    list_display = "pk", "name", "description_short", "price", "discount", "archived"
    # кликабельная ссылка будет на этих полях:
    list_display_links = "pk", "name"
    ordering = "name", "pk"
    # по каким фичам можно искать
    search_fields = "name", "description", "price"
    # ограничиваем видимость только полей "name", "description"
    fieldsets = [
        (
            None,
            {
                "fields": ("name", "description"),
            },
        ),
        # в отдельном окне это все будет отображаться
        (
            "Price options",
            {
                "fields": ("price", "discount"),
                # закрывающееся окно
                "classes": ("collapse", "wide"),
            },
        ),
        (
            "Extra options",
            {
                "fields": ("archived",),
                "classes": ("collapse",),
                # описываем, что это за кнопка
                "description": "Extra option. Field 'archived' is for soft delete",
            },
        ),
        (
            "Images",
            {
                "fields": ("preview",),
            },
        ),
    ]

    def description_short(self, obj: Product) -> str:
        if len(obj.description) < 48:
            return obj.description
        return obj.description[:48] + "..."

    def import_csv(self, request: HttpRequest) -> HttpResponse:
        if request.method == "GET":
            form = CSVImportForm()
            context = {
                "form": form,
            }
            return render(request, "admin/csv_form.html", context)
        form = CSVImportForm(request.POST, request.FILES)
        if not form.is_valid():
            context = {
                "form": form,
            }
            return render(request, "admin/csv_form.html", context, status=400)

        save_csv_products(
            file=form.files["csv_file"].file,
            encoding=request.encoding,
        )
        self.message_user(request, "Data from CSV was imported")
        return redirect("..")

    def get_urls(self):
        urls = super().get_urls()
        new_urls = [
            path("import-products-csv/", self.import_csv, name="import_products_csv")
        ]
        return new_urls + urls


class ProductInline(admin.StackedInline):
    # through - выводим не просто все продукты, а только те, которые связаны с ордером
    model = Order.products.through


# admin.site.register(Product, ProductAdmin)
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = "delivery_address", "discount_code", "created_at", "user_verbose"
    inlines = [ProductInline]
    change_list_template = "shopapp/orders-changelist.html"

    def get_queryset(self, request):
        return Order.objects.select_related("user").prefetch_related("products")
        # select_related - для связей ForeignKey (один-ко-многим) - тут к каждому заказу прикрепляем юзера
        # prefetch_related - для связей ManyToManyField - к каждому заказу только те продукты, которые там есть

    def user_verbose(self, obj: Order) -> str:
        """Вывод именно имени пользователя"""
        return obj.user.first_name or obj.user.username

    def import_csv(self, request: HttpRequest) -> HttpResponse:
        if request.method == "GET":
            form = CSVImportForm()
            context = {
                "form": form,
            }
            return render(request, "admin/csv_form.html", context)
        form = CSVImportForm(request.POST, request.FILES)
        if not form.is_valid():
            context = {
                "form": form,
            }
            return render(request, "admin/csv_form.html", context, status=400)

        save_csv_orders(
            file=form.files["csv_file"].file,
            encoding=request.encoding,
        )
        self.message_user(request, "Data from CSV was imported")
        return redirect("..")

    def get_urls(self):
        urls = super().get_urls()
        new_urls = [
            path("import-orders-csv/", self.import_csv, name="import_orders_csv")
        ]
        return new_urls + urls
