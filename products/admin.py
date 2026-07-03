from django.contrib import admin
from .models import Product, ProductImage


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductImageInline]

    list_display = (
        "name",
        "brand",
        "marketplace",
        "product_id",
        "seller",
        "created_at",
    )

    search_fields = (
        "name",
        "brand",
        "seller",
    )

    list_filter = (
        "marketplace",
    )


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ("product", "category", "uploaded_at")
    list_filter = ("category",)