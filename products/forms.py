from django import forms
from .models import Product


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={"class": "form-control", "multiple": True}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        if isinstance(data, (list, tuple)):
            return [super(MultipleFileField, self).clean(d, initial) for d in data]
        return super().clean(data, initial)


class ProductForm(forms.ModelForm):
    # Product image(s) are required, bill/invoice images are required as
    # proof of purchase, defect images are optional (only if the product
    # actually arrived damaged/faulty).
    product_images = MultipleFileField(required=True)
    bill_images = MultipleFileField(required=True)
    defect_images = MultipleFileField(required=False)

    class Meta:
        model = Product
        fields = [
            "name",
            "brand",
            "marketplace",
            "product_id",
            "seller",
            "product_url",
            "image",
            "description",
        ]
        widgets = {
            "marketplace": forms.TextInput(attrs={"readonly": "readonly"}),
            "product_id": forms.TextInput(attrs={"readonly": "readonly"}),
            "product_url": forms.URLInput(attrs={"readonly": "readonly"}),
        }