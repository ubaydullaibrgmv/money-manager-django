from decimal import Decimal
import json
from django.core.serializers.json import DjangoJSONEncoder
from django.db.models import Sum
from django.db.models.functions import ExtractMonth
from django.utils import timezone, translation
from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.db.models import F
from transactions.models import Transaction, CurrencyRate
from wallets.models import Wallet
from django.db.models.functions import Coalesce
from django.db.models import Value


class DashboardView(LoginRequiredMixin, View):
    def get(self, request):
        # Hammasini vaqtincha o'chirib, faqat buni qoldiring
        return render(request, 'dashboard/index.html', {
            'expense_labels': json.dumps(["Test"]),
            'expense_values': json.dumps([100]),
            'monthly_stats': json.dumps([]),
        })