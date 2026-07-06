from django.core.management import BaseCommand
from shopapp.models import User, Order

# class Command(BaseCommand):
#     """Create new order"""

#     def handle(self, *args, **options):
#         self.stdout.write("Create order")

#         user = User.objects.get(username="denis")

#         order = Order.objects.get_or_create(
#             delivery_adress="Novaya street", discount_code="SALE123", user=user
#         )
#         self.stdout.write(f"Created order {order}")


class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument("--username", type=str, help="Username of the user")
        parser.add_argument("--delivery_address", type=str, help="Delivery address")
        parser.add_argument("--discount_code", type=str, help="Discount code")

    def handle(self, *args, **options):
        username = options["username"]
        delivery_address = options["delivery_address"]
        discount_code = options["discount_code"]

        if not username:
            self.stdout.write(self.style.ERROR("Please provide a username"))
            return

        user = User.objects.get(username=username)
        order, created = Order.objects.get_or_create(
            delivery_address=delivery_address or "xxx",
            discount_code=discount_code or "12341234",
            user=user,
        )

        if created:
            self.stdout.write(self.style.SUCCESS(f"Order created for user {username}"))
        else:
            self.stdout.write(
                self.style.WARNING(f"Order already exists for user {username}")
            )


#  так команду будет удобнее проверять, в консоли можно будет написать
# python manage.py create_order --username denis --delivery_address "Old street" --discount_code test
