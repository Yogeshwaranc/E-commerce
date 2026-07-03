from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .forms import RegisterForm

def register_view(request):
    if request.user.is_authenticated:
        return redirect("product_list")
    
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.save()
            messages.success(request, "Registration successful! You can now log in.")
            return redirect("login")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect("product_list")
        
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            # AuthenticationForm already authenticated the user during
            # is_valid(); calling authenticate() again was redundant and,
            # since it dropped the "request" kwarg, bypassed any
            # request-aware auth backends (e.g. throttling/axes backends).
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect("product_list")
        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, "accounts/login.html", {"form": form})

def logout_view(request):
    # Logging out on a GET request lets any third-party page trigger it
    # (e.g. <img src="/accounts/logout/">), which is a CSRF-style nuisance.
    # The template already POSTs to this view, so only POST needs to work.
    if request.method == "POST":
        logout(request)
        messages.success(request, "You have logged out successfully.")
    return redirect("product_list")
