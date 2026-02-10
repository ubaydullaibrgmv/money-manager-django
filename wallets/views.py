from decimal import Decimal, InvalidOperation
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.db.models.functions import ExtractMonth
from .models import Wallet
from .forms import WalletForm
from transactions.models import Transaction, CurrencyRate
from transactions.forms import TransactionForm
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.db.models import Count, Q
from support.models import Conversation
from transactions.models import Category, CurrencyRate
from django.contrib.auth import get_user_model


class WalletListView(LoginRequiredMixin, View):
    def get(self, request):
        user = request.user
        wallets = Wallet.objects.filter(user=user)

        main_curr = user.preferred_currency
        total_balance = Decimal('0.00')

        for wallet in wallets:
            if wallet.currency == main_curr:
                total_balance += wallet.balance
            else:
                rate_obj = CurrencyRate.objects.filter(
                    from_currency=wallet.currency,
                    to_currency=main_curr
                ).first()
                if rate_obj:
                    total_balance += (wallet.balance * rate_obj.rate)
                else:
                    total_balance += wallet.balance

        transactions = Transaction.objects.filter(
            user=user,
            type__in=['income', 'expense']
        ).select_related('category', 'wallet').order_by('-date', '-created_at')[:20]

        expense_data = Transaction.objects.filter(
            user=user, type='expense'
        ).values('category__name_uz').annotate(total=Sum('amount'))

        income_data = Transaction.objects.filter(
            user=user, type='income'
        ).annotate(month=ExtractMonth('date')).values('month').annotate(total=Sum('amount')).order_by('month')

        context = {
            "wallets": wallets,
            "total_balance": total_balance,
            "main_currency": main_curr,
            "transactions": transactions,
            "form": WalletForm(),
            "transaction_form": TransactionForm(user=user),
            "expense_data": expense_data,
            "income_data": income_data,
        }
        return render(request, "wallets/wallet_list.html", context)

    def post(self, request):
        if "submit_wallet" in request.POST:
            form = WalletForm(request.POST)
            if form.is_valid():
                wallet = form.save(commit=False)
                wallet.user = request.user
                wallet.save()
                messages.success(request, "Hamyon qo'shildi!")
            else:
                messages.error(request, "Hamyon ma'lumotlarida xatolik!")

        elif "submit_transaction" in request.POST:
            form = TransactionForm(request.POST, user=request.user)
            if form.is_valid():
                transaction_obj = form.save(commit=False)
                transaction_obj.user = request.user
                transaction_obj.save()
                messages.success(request, "Amaliyot saqlandi!")
            else:
                messages.error(request, "Mablag' yetarli emas yoki ma'lumot xato!")

        return redirect("wallets:list")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_staff:
            return redirect('wallets:admin_users_chat')
        return super().dispatch(request, *args, **kwargs)

class WalletUpdateView(LoginRequiredMixin, View):
    def get(self, request, pk):
        wallet = get_object_or_404(Wallet, pk=pk, user=request.user)
        form = WalletForm(instance=wallet)
        return render(request, "wallets/wallet_form.html", {"form": form, "wallet": wallet})

    def post(self, request, pk):
        wallet = get_object_or_404(Wallet, pk=pk, user=request.user)
        form = WalletForm(request.POST, instance=wallet)
        if form.is_valid():
            form.save()
            messages.success(request, "Yangilandi! ")
            return redirect("wallets:list")
        return render(request, "wallets/wallet_form.html", {"form": form, "wallet": wallet})

class WalletDeleteView(LoginRequiredMixin, View):
    def get(self, request, pk):
        wallet = get_object_or_404(Wallet, pk=pk, user=request.user)
        return render(request, "wallets/wallet_confirm_delete.html", {"wallet": wallet})

    def post(self, request, pk):
        wallet = get_object_or_404(Wallet, pk=pk, user=request.user)
        wallet.delete()
        messages.warning(request, "Hamyon o'chirildi! ")
        return redirect("wallets:list")


User = get_user_model()


@method_decorator(staff_member_required, name='dispatch')
class AdminUserChatView(View):
    def get(self, request):
        users = User.objects.filter(is_staff=False).order_by('-id')
        conversations = Conversation.objects.annotate(
            unread_count=Count('messages', filter=Q(messages__sender_type='user', messages__is_read=False))
        ).order_by("-updated_at")
        return render(request, 'admin_panel/users_chat.html', {'users': users, 'conversations': conversations})

@method_decorator(staff_member_required, name='dispatch')
class AdminCategoryView(View):
    def get(self, request):
        categories = Category.objects.all().order_by('type')
        return render(request, 'admin_panel/categories.html', {'categories': categories})

    def post(self, request):
        if 'add_category' in request.POST:
            name_uz = request.POST.get('name_uz')
            cat_type = request.POST.get('type')
            Category.objects.create(name_uz=name_uz, type=cat_type)
        elif 'delete_category' in request.POST:
            cat_id = request.POST.get('cat_id')
            get_object_or_404(Category, id=cat_id).delete()
        return redirect('wallets:admin_categories')

@method_decorator(staff_member_required, name='dispatch')
class AdminCurrencyView(View):
    def get(self, request):
        currencies = CurrencyRate.objects.all()
        return render(request, 'admin_panel/currency.html', {'currencies': currencies})

    def post(self, request):
        if 'update_rate' in request.POST:
            rate_id = request.POST.get('rate_id')
            new_val = request.POST.get('new_rate').replace(',', '.')
            rate_obj = get_object_or_404(CurrencyRate, id=rate_id)
            try:
                rate_obj.rate = Decimal(new_val)
                rate_obj.save()
            except (InvalidOperation, ValueError):
                pass
        return redirect('wallets:admin_currency')