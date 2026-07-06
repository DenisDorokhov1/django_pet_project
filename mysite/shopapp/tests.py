from string import ascii_letters
from random import choices
from django.test import TestCase
from django.contrib.auth.models import User, Permission
from django.urls import reverse
from django.conf import settings

from import_export.mysite.shopapp.models import Product, Order


class ProductCreateViewTestCase(TestCase):

    def setUp(self):
        # Этот метод запускается между каждым тестом.
        # Создаем тестового пользователя
        self.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )
        # Логиним клиента. Теперь все запросы self.client.post
        # будут идти от имени этого пользователя
        self.client.force_login(self.user)

        # создаем рандомное название продукта из 10 символов
        self.product_name = "".join(choices(ascii_letters, k=10))
        # удаляем продукт с именем product_name, если такой есть
        Product.objects.filter(name=self.product_name).delete()

    def test_create_product(self):
        response = self.client.post(
            reverse("shopapp:product_create"),
            {
                "name": self.product_name,
                "price": "2000",
                "description": "wooden",
                "discount": "10",
            },
        )
        self.assertRedirects(response, reverse("shopapp:products_list"))
        self.assertTrue(Product.objects.filter(name=self.product_name).exists())


class ProductsDetailesViewTestCase(TestCase):

    @classmethod
    def setUpClass(cls):
        "Создаем тестовго пользователя и продукт"
        cls.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )
        cls.product = Product.objects.create(name="Batman", created_by=cls.user)

    def setUp(self):
        "Логинимся под пользователем,"
        "эта ф-я будет выполняться каждый раз перед запуском теста"
        self.client.force_login(self.user)

    @classmethod
    def tearDownClass(cls):
        cls.product.delete()

    def test_get_product(self):
        response = self.client.get(
            reverse("shopapp:product_details", kwargs={"pk": self.product.pk})
        )
        self.assertEqual(response.status_code, 200)

    def test_get_product_and_check_content(self):
        response = self.client.get(
            reverse("shopapp:product_details", kwargs={"pk": self.product.pk})
        )
        self.assertContains(response, self.product.name)


class ProductsListViewTestCase(TestCase):
    fixtures = [
        "products-fixtures.json",
        "groups-fixtures.json",
        "users_groups-fixtures.json",
        "users-fixtures.json",
    ]

    def test_product(self):
        response = self.client.get(reverse("shopapp:products_list"))
        products = Product.objects.filter(archived=False).all()
        for product in products:
            self.assertContains(response, product.name)

        products_ = response.context["products"]
        # потому что в ProductsListView передавали как
        # context_object_name = "products"
        # for p, p_ in zip(products, products_):
        #     # проверяем, что данные из БД и то, что есть в контексте запроса - одно и то же
        #     self.assertEqual(p.pk, p_.pk)
        self.assertQuerysetEqual(
            qs=products, values=[p.pk for p in products_], transform=lambda p: p.pk
        )
        # qs - какие данные надо получить, values - какие данные получили в ответе
        # transform - как преобразовать данные из qs, чтобы сравнить с values
        self.assertTemplateUsed(response, "shopapp/products-list.html")


class OrdersListViewTestCase(TestCase):

    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()

    def setUp(self):
        self.client.force_login(self.user)

    def test_orders_view(self):
        response = self.client.get(reverse("shopapp:orders_list"))
        self.assertContains(response, "Orders")

    def test_orders_view_not_authenticated(self):
        self.client.logout()
        # выходим из юзера и проверяем, что при переходе на список заказов,
        # прежде, чем его увидлеть, нас отправит на страницу логина
        response = self.client.get(reverse("shopapp:orders_list"))
        self.assertIn(str(settings.LOGIN_URL), response.url)
        self.assertEqual(response.status_code, 302)


class ProductsExportViewTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )
        self.client.force_login(self.user)

    def tearDown(self):
        self.user.delete()

    fixtures = [
        "products-fixtures.json",
        "groups-fixtures.json",
        "users_groups-fixtures.json",
        "users-fixtures.json",
    ]

    def test_get_products_view(self):
        response = self.client.get(reverse("shopapp:products-export"))
        self.assertEqual(response.status_code, 200)
        products = Product.objects.order_by("pk").all()
        expected_data = [
            {
                "pk": product.pk,
                "name": product.name,
                "price": str(product.price),
                "archived": product.archived,
            }
            for product in products
        ]
        products_data = response.json()
        self.assertEqual(
            products_data["products"],
            expected_data,
        )


class OrderDetailViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(
            username="testuser", password="testpassword"
        )
        permission = Permission.objects.get(codename="view_order")
        cls.user.user_permissions.add(permission)

    def setUp(self):
        self.client.force_login(self.user)
        self.order = Order.objects.create(
            discount_code="Test", delivery_address="Test street", user_id=self.user.pk
        )

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()

    def tearDown(self):
        self.order.delete()

    def test_order_details(self):
        # убедитесь, что в теле ответа есть адрес заказа
        response = self.client.get(
            reverse("shopapp:order_details", kwargs={"pk": self.order.pk})
        )
        self.assertContains(response, self.order.delivery_address)

        # убедитесь, что в теле ответа есть промокод
        self.assertContains(response, self.order.discount_code)

        # убедитесь, что в контексте ответа тот же заказ, который был создан перед тестом
        order_in_context = response.context["object"]
        self.assertEqual(order_in_context.pk, self.order.pk)


class OrdersExportTestCase(TestCase):
    "Реализуйте view-функцию/класс для выгрузки информации по заказам"

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword",
            is_staff=True,
        )
        self.client.force_login(self.user)

    def tearDown(self):
        self.user.delete()

    fixtures = [
        "products-fixtures.json",
        "groups-fixtures.json",
        "users_groups-fixtures.json",
        "users-fixtures.json",
        "orders-fixtures.json",
    ]

    def test_get_orders_view(self):
        response = self.client.get(reverse("shopapp:orders-export"))
        self.assertEqual(response.status_code, 200)

        orders = Order.objects.prefetch_related("products").order_by("pk").all()
        expected_data = [
            {
                "pk": order.pk,
                "delivery_address": order.delivery_address,
                "discount_code": order.discount_code,
                "user_id": order.user_id,
                "products_id": [product.pk for product in order.products.all()],
            }
            for order in orders
        ]
        orders_data = response.json()
        self.assertEqual(
            orders_data["orders"],
            expected_data,
        )
