from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from products.models import Product
from .models import Review
from .forms import ReviewForm
from .ocr_utils import process_and_blur_invoice

@login_required
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    # Nothing previously stopped the same user from posting an unlimited
    # number of reviews for one product, which would also skew avg_rating.
    if Review.objects.filter(product=product, user=request.user).exists():
        messages.info(request, "You have already reviewed this product.")
        return redirect("product_detail", product_id=product.id)

    if request.method == "POST":
        form = ReviewForm(request.POST, request.FILES)
        if form.is_valid():
            review_obj = form.save(commit=False)
            review_obj.product = product
            review_obj.user = request.user
            # Save initially to write files on disk
            review_obj.save()
            
            # Perform OCR PII redaction and save again
            if review_obj.invoice:
                process_and_blur_invoice(review_obj)
                review_obj.save()
                
            messages.success(request, "Review submitted successfully!")
            return redirect("product_detail", product_id=product.id)
    else:
        form = ReviewForm()
    return render(request, "reviews/add_review.html", {"form": form, "product": product})
