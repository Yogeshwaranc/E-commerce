from django.db import models


class Product(models.Model):

    MARKETPLACE_CHOICES = [
        ("Amazon", "Amazon"),
        ("Flipkart", "Flipkart"),
    ]

    name = models.CharField(max_length=255)
    brand = models.CharField(max_length=100)
    marketplace = models.CharField(
        max_length=20,
        choices=MARKETPLACE_CHOICES
    )
    seller = models.CharField(max_length=255, blank=True, default="")
    product_url = models.URLField(max_length=700)
    product_id = models.CharField(max_length=100)
    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("marketplace", "product_id")

    def __str__(self):
        return self.name


class ProductImage(models.Model):

    CATEGORY_CHOICES = [
        ("product", "Product Image"),
        ("bill", "Bill / Invoice"),
        ("defect", "Defect Image"),
    ]

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="images"
    )
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )
    image = models.ImageField(upload_to="products/gallery/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_category_display()} - {self.product.name}"