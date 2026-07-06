from django.core.management import BaseCommand
from import_export.mysite.shopapp.models import Order, Product


class Command(BaseCommand):
    """Update product"""

    def handle(self, *args, **options):
        order = Order.objects.first()
        if not order:
            self.stdout.write("no order found")
            return
        products = Product.objects.all()

        for product in products:
            order.products.add(product)

        order.save()
        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully added prodcuts {order.products.all()} to order {order}"
            )
        )
