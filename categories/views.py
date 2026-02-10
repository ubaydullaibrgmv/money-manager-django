from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from .models import Category
from .forms import CategoryForm


@login_required
def category_list(request):
    if request.user.is_staff:
        categories = Category.objects.all().order_by('type', 'name_uz')
    else:
        categories = Category.objects.filter(
            Q(user=request.user) | Q(user__isnull=True)
        ).order_by('type', 'name_uz')

    return render(request, 'categories/category_list.html', {'categories': categories})


@login_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, user=request.user)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = None if request.user.is_staff else request.user
            category.save()
            return redirect('categories:list')
    else:
        form = CategoryForm(user=request.user)

    return render(request, 'categories/category_form.html', {'form': form, 'title': 'Yangi kategoriya'})


@login_required
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)

    if not request.user.is_staff and category.user != request.user:
        raise PermissionDenied

    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category, user=request.user)
        if form.is_valid():
            form.save()
            return redirect('categories:list')
    else:
        form = CategoryForm(instance=category, user=request.user)

    return render(request, 'categories/category_form.html', {'form': form, 'title': 'Kategoriyani tahrirlash'})


@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)

    if not request.user.is_staff and category.user != request.user:
        raise PermissionDenied

    if request.method == 'POST':
        category.delete()
        return redirect('categories:list')

    return render(request, 'categories/category_confirm_delete.html', {'category': category})