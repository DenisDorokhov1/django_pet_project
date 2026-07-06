from django.core.management import BaseCommand
from import_export.mysite.shopapp.models import Product


class Command(BaseCommand):
    """Create new products"""

    def handle(self, *args, **options):
        # Ниже - аналог обычного print(), но правильнее.
        # Он гарантирует, что сообщение будет выведено в стандартный поток вывода терминала.
        self.stdout.write("Create products")

        products_name = ["Apples", "Bananas", "Kiwis"]

        # get_or_create - либо созданы новые записи, либо они будут вытащены
        for i_product in products_name:
            product, created = Product.objects.get_or_create(name=i_product)
            self.stdout.write(f"Created product {product.name}")
        self.stdout.write(self.style.SUCCESS("Prodcuts created"))
        # return super().handle(*args, **options)
