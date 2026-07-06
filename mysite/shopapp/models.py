from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


def product_preview_directory_path(instance: "Product", filename: str) -> str:

    # Когда тип записан строкой "Product", Python не ссылаться на класс в момент чтения этой строчки.
    # пишется Product в кавычках, чтобы не было ошибки NameError: name 'Product' is not defined
    return "products/product_{pk}/preview/{filename}".format(
        pk=instance.pk,
        filename=filename,
    )


class Product(models.Model):
    """
    Model is for products in the online shop

    Orders are available here: :model:`shopapp.Order`
    """

    class Meta:
        ordering = ["name", "price"]
        verbose_name_plural = "products"

    # CharField - небольшой текст
    name = models.CharField(max_length=100)
    # TextField длинный текст
    description = models.TextField(null=False, blank=True)
    price = models.DecimalField(default=0, max_digits=8, decimal_places=2)
    count = models.PositiveSmallIntegerField(default=10)
    discount = models.SmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    archived = models.BooleanField(default=False)
    preview = models.ImageField(
        null=True, blank=True, upload_to=product_preview_directory_path
    )
    # created_by = models.ForeignKey(User, on_delete=models.PROTECT)


    def __str__(self) -> str:
        return f"Product (pk={self.pk}, name={self.name!r})"
    
    def get_absolute_url(self):
        "Метод, позволяющий напрямую брать ссылку на продукт"
        return reverse("shopapp:product_details", kwargs={"pk": self.pk})
    


def product_images_directory_path(instance: "ProductImage", filename: str) -> str:
    return "products/product_{pk}/images/{filename}".format(
        pk=instance.product.pk,
        filename=filename,
    )


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to=product_images_directory_path)
    description = models.CharField(max_length=200, null=False, blank=False)


class Order(models.Model):
    delivery_address = models.TextField(null=True, blank=True)
    discount_code = models.CharField(max_length=50, null=False, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    # защищаем заказы от удаления пользователя через on_delete=models.PROTECT
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    products = models.ManyToManyField(Product, related_name="orders")
    receipt = models.FileField(null=True, upload_to="orders/receipts/")
