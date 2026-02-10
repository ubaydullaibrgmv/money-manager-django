from decimal import Decimal
import json
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views import View
from django.core.serializers.json import DjangoJSONEncoder
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Transaction, Transfer, CurrencyRate, Category
from wallets.models import Wallet
from django.views.generic import ListView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Transaction


class TransferView(LoginRequiredMixin, View):
    def get(self, request):
        wallets = Wallet.objects.filter(user=request.user)
        transfers = Transfer.objects.filter(user=request.user).order_by('-date')
        rates = list(CurrencyRate.objects.values('from_currency', 'to_currency', 'rate'))
        rates_json = json.dumps(rates, cls=DjangoJSONEncoder)
        return render(request, "transactions/transfer_list.html", {
            "wallets": wallets,
            "transfers": transfers,
            "rates_json": rates_json
        })

    def post(self, request):
        from_id = request.POST.get('from_wallet')
        to_id = request.POST.get('to_wallet')

        try:
            amount_sent = Decimal(request.POST.get('amount_sent') or 0)
        except (ValueError, TypeError):
            messages.error(request, "Summa formati xato!")
            return redirect("transactions:transfer_list")

        from_w = get_object_or_404(Wallet, id=from_id, user=request.user)
        to_w = get_object_or_404(Wallet, id=to_id, user=request.user)

        if from_w == to_w:
            messages.error(request, "Bir xil hamyon orasida o'tkazma qilib bo'lmaydi!")
            return redirect("transactions:transfer_list")

        rate_obj = CurrencyRate.objects.filter(from_currency=from_w.currency, to_currency=to_w.currency).first()
        rate = rate_obj.rate if rate_obj else Decimal('1.0')
        amount_received = (amount_sent * rate).quantize(Decimal('0.01'))

        try:
            Transfer.objects.create(
                user=request.user,
                from_wallet=from_w,
                to_wallet=to_w,
                amount_sent=amount_sent,
                amount_received=amount_received,
                exchange_rate=rate,
                note=request.POST.get('note', '')
            )
            messages.success(request, "O'tkazma muvaffaqiyatli amalga oshirildi!")
        except ValidationError as e:
            messages.error(request, e.message if hasattr(e, 'message') else str(e))
        except Exception as e:
            messages.error(request, "Kutilmagan xatolik yuz berdi.")

        return redirect("transactions:transfer_list")


@method_decorator(staff_member_required, name='dispatch')
class CurrencyRateListView(LoginRequiredMixin, View):
    def get(self, request):
        rates = CurrencyRate.objects.all().order_by('from_currency')
        return render(request, "transactions/currency_rates.html", {"rates": rates})

    def post(self, request):
        from_curr = request.POST.get('from_currency', '').upper()
        to_curr = request.POST.get('to_currency', '').upper()
        rate_val = request.POST.get('rate')
        if from_curr and to_curr and rate_val:
            CurrencyRate.objects.update_or_create(
                from_currency=from_curr, to_currency=to_curr,
                defaults={'rate': Decimal(rate_val)}
            )
        return redirect("transactions:currency_rates")


class TransactionListView(LoginRequiredMixin, View):
    def get(self, request):
        queryset = Transaction.objects.filter(user=request.user).order_by('-date', '-created_at')
        category_id = request.GET.get('category')
        wallet_id = request.GET.get('wallet')
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        date_range = request.GET.get('date_range')
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        if wallet_id:
            queryset = queryset.filter(wallet_id=wallet_id)
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        if not (start_date or end_date) and date_range == 'month':
            queryset = queryset.filter(date__month=timezone.now().month, date__year=timezone.now().year)
        user_categories = Category.objects.filter(
            Q(user=request.user) | Q(user__isnull=True)
        )
        return render(request, "transactions/transaction_list.html", {
            "transactions": queryset,
            "wallets": Wallet.objects.filter(user=request.user),
            "categories": user_categories,
            "start_date": start_date,
            "end_date": end_date,
        })


class TransactionUpdateView(LoginRequiredMixin, UpdateView):
    model = Transaction
    template_name = 'transactions/transaction_form.html'
    fields = ['amount', 'category', 'wallet', 'type', 'date', 'note']

    def get_success_url(self):
        return reverse_lazy('transactions:transaction_list')

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = "Tranzaksiyani tahrirlash"
        return context


class TransactionDeleteView(LoginRequiredMixin, DeleteView):
    model = Transaction
    template_name = 'transactions/transaction_confirm_delete.html'
    success_url = reverse_lazy('transactions:transaction_list')

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)