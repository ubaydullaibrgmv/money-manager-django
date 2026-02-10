from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from .models import User
from .forms import RegisterForm, LoginForm

@login_required
def profile_settings(request):
    if request.method == 'POST':
        new_currency = request.POST.get('preferred_currency')
        if new_currency in dict(request.user.CURRENCY_CHOICES):
            request.user.preferred_currency = new_currency
            request.user.save()
            messages.success(request, "Sozlamalar saqlandi!")
            return redirect('dashboard:index')

    return render(request, 'users/settings.html')

def register_view(request):
    if request.user.is_authenticated:
        return redirect("wallets:list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data["phone_number"]
            first_name = form.cleaned_data["first_name"]
            last_name = form.cleaned_data["last_name"]
            password = form.cleaned_data["password1"]
            user = User.objects.create_user(
                phone_number=phone,
                first_name=first_name,
                last_name=last_name,
                password=password
            )
            messages.success(request, "Ro'yxatdan muvaffaqiyatli o'tdingiz!")
            login(request, user)
            return redirect("wallets:list")
        else:
            messages.error(request, "Iltimos, xatolarni tuzating.")
    else:
        form = RegisterForm()
    return render(request, "users/register.html", {"form": form})

def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect("wallets:admin_users_chat")
        return redirect("wallets:list")

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data["phone_number"]
            password = form.cleaned_data["password"]
            user = authenticate(request, phone_number=phone, password=password)

            if user is not None:
                login(request, user)
                if user.is_staff:
                    return redirect("wallets:admin_users_chat")
                else:
                    return redirect("wallets:list")
            else:
                messages.error(request, "Telefon raqam yoki parol noto‘g‘ri!")
    else:
        form = LoginForm()
    return render(request, "users/login.html", {"form": form})

@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "Siz tizimdan chiqdingiz.")
    return redirect("users:login")

@staff_member_required
def admin_user_list(request):
    users = User.objects.filter(is_staff=False).order_by('-id')
    return render(request, "users/admin_user_list.html", {"users": users})

@staff_member_required
def admin_user_delete(request, pk):
    user_to_delete = get_object_or_404(User, pk=pk)
    if not user_to_delete.is_staff:
        user_to_delete.delete()
        messages.success(request, "Foydalanuvchi tizimdan o'chirildi! 🗑️")
    else:
        messages.error(request, "Admin profilini o'chirib bo'lmaydi!")

    return redirect("wallets:admin_users_chat")