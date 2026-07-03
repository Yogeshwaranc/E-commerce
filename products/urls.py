from django.urls import path
from . import views

urlpatterns = [
    path("", views.homepage, name="homepage"),
    path("products/", views.product_list, name="product_list"),
    path("product/<int:product_id>/", views.product_detail, name="product_detail"),
    path("product/add/", views.add_product, name="add_product"),
]