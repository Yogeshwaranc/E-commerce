from django.shortcuts import render, redirect, get_object_or_404
from django.db import models, IntegrityError, transaction
from django.db.models import Avg
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Product, ProductImage
from .utils import detect_marketplace, extract_product_id
from .forms import ProductForm
from reviews.models import Review

def homepage(request):
    query = request.GET.get("q", "")
    if query:
        products = Product.objects.filter(
            models.Q(name__icontains=query) | models.Q(brand__icontains=query)
        ).order_by("-created_at")
    else:
        products = Product.objects.all().order_by("-created_at")[:10]
        
    latest_reviews = Review.objects.all().order_by("-created_at")[:5]
    
    return render(request, "products/homepage.html", {
        "products": products,
        "latest_reviews": latest_reviews,
        "query": query
    })

def product_list(request):
    query = request.GET.get("q", "")
    if query:
        products = Product.objects.filter(
            models.Q(name__icontains=query) | models.Q(brand__icontains=query)
        ).order_by("-created_at")
    else:
        products = Product.objects.all().order_by("-created_at")
        
    return render(request, "products/product_list.html", {
        "products": products,
        "query": query
    })

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    reviews = product.reviews.all().order_by("-created_at")
    avg_rating = reviews.aggregate(Avg("rating"))["rating__avg"]

    all_images = product.images.all()

    return render(request, "products/product_detail.html", {
        "product": product,
        "reviews": reviews,
        "avg_rating": round(avg_rating, 1) if avg_rating else None,
        "reviews_count": reviews.count(),
        "product_gallery": all_images.filter(category="product"),
        "bill_gallery": all_images.filter(category="bill"),
        "defect_gallery": all_images.filter(category="defect"),
    })

@login_required
def add_product(request):
    if request.method == "POST":
        # Step 1: Detect/Parse URL
        if "detect_url" in request.POST:
            url = request.POST.get("product_url", "")
            marketplace = detect_marketplace(url)
            product_id = extract_product_id(url)
            
            if not marketplace or not product_id:
                messages.error(request, "Invalid URL. Please paste a valid Amazon or Flipkart URL.")
                return render(request, "products/add_product.html", {"url": url})
            
            # Check if product already exists
            existing_product = Product.objects.filter(marketplace=marketplace, product_id=product_id).first()
            if existing_product:
                messages.info(request, "Product already exists in database.")
                return redirect("product_detail", product_id=existing_product.id)
                
            # Render the form with pre-filled readonly values
            form = ProductForm(initial={
                "product_url": url,
                "marketplace": marketplace,
                "product_id": product_id
            })
            return render(request, "products/add_product.html", {
                "form": form,
                "detected": True,
                "url": url,
                "marketplace": marketplace,
                "product_id": product_id
            })
            
        # Step 2: Form submission to save product
        elif "save_product" in request.POST:
            form = ProductForm(request.POST, request.FILES)

            # The marketplace/product_id inputs are only HTML "readonly",
            # which does not stop a user from editing the POST body directly
            # (browser devtools, curl, etc). The comment here previously
            # claimed this was safe -- it wasn't. Re-derive both values from
            # the submitted product_url on the server so they can't be
            # spoofed to collide with (or impersonate) another product.
            submitted_url = request.POST.get("product_url", "")
            real_marketplace = detect_marketplace(submitted_url)
            real_product_id = extract_product_id(submitted_url)

            if not real_marketplace or not real_product_id:
                messages.error(request, "Invalid product URL. Please start over.")
                return render(request, "products/add_product.html", {"url": submitted_url})

            if form.is_valid():
                product = form.save(commit=False)
                product.marketplace = real_marketplace
                product.product_id = real_product_id
                try:
                    with transaction.atomic():
                        product.save()

                        for f in request.FILES.getlist("product_images"):
                            ProductImage.objects.create(product=product, category="product", image=f)
                        for f in request.FILES.getlist("bill_images"):
                            ProductImage.objects.create(product=product, category="bill", image=f)
                        for f in request.FILES.getlist("defect_images"):
                            ProductImage.objects.create(product=product, category="defect", image=f)
                except IntegrityError:
                    # Two requests detected the same new product at once and
                    # both passed the earlier "does it exist" check; the
                    # unique_together constraint is the real guard, but
                    # previously this crashed with an unhandled 500 instead
                    # of recovering gracefully.
                    existing_product = Product.objects.filter(
                        marketplace=real_marketplace, product_id=real_product_id
                    ).first()
                    messages.info(request, "Product already exists in database.")
                    return redirect("product_detail", product_id=existing_product.id)

                messages.success(request, "Product added successfully!")
                return redirect("product_detail", product_id=product.id)
            else:
                return render(request, "products/add_product.html", {
                    "form": form,
                    "detected": True,
                })
                
    return render(request, "products/add_product.html")