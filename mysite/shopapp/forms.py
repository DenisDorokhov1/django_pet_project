from django import forms
from django.forms.widgets import FileInput
from .models import Product, Order
from django.contrib.auth.models import Group

# можно загружать уже установленные валидаторы
from django.core import validators

# class ProductForm(forms.Form):
#     name = forms.CharField(max_length=100)
#     # decimal_places - не больше 2-х числе после зпт
#     price = forms.DecimalField(min_value=1, max_value=1000000, decimal_places=2)
#     description = forms.CharField(
#         label="Product description",
#         # регулрием кол-во отображающихся строк
#         widget=forms.Textarea(attrs={"rows": 5, "cols": 30}),
#         # проверка, что в описании есть слово great
#         validators=[
#             validators.RegexValidator(
#                 regex=r"great", message="Field must contain the word 'great'"
#             )
#         ],
#     )


class MultipleFileInput(FileInput):
    """Кастомный виджет для загрузки нескольких файлов"""

    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    """Поле формы для загрузки нескольких файлов"""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result


# можно создать класс, который будет мгновенно принимать все поля, которые есть в модели
class ProductForm(forms.ModelForm):

    class Meta:
        model = Product
        fields = "name", "price", "description", "discount", "preview"

        # позволяет загружать несколько фото одновременно

    images = MultipleFileField(required=False)


class OrderForm(forms.ModelForm):
    delivery_address = forms.CharField(
        validators=[
            validators.RegexValidator(
                regex=r"street", message="Fields must contain the word 'street'"
            )
        ]
    )

    class Meta:
        model = Order
        fields = ["user", "delivery_address", "discount_code", "products"]
        # у каждого товара будет галочка
        widgets = {
            "products": forms.CheckboxSelectMultiple(),
        }


class GroupForm(forms.ModelForm):

    class Meta:
        model = Group
        fields = ("name",)

class CSVImportForm(forms.Form):
    csv_file = forms.FileField()
