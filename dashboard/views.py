from decimal import Decimal
import json
from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View



class DashboardView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, 'dashboard/index.html', {
            'expense_labels': json.dumps(["Test"]),
            'expense_values': json.dumps([100]),
            'monthly_stats': json.dumps([]),
        })