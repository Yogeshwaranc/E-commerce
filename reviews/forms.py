from django import forms
from .models import Review

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "title", "review", "invoice"]
        widgets = {
            "rating": forms.Select(choices=[(i, str(i)) for i in range(1, 6)], attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Review title"}),
            "review": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Write your detailed review here"}),
            "invoice": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }
