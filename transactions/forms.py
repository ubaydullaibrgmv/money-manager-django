from django import forms
from .models import Transaction
from wallets.models import Wallet
from categories.models import Category
from django.core.exceptions import ValidationError
from django.db.models import Q


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ["wallet", "category", "type", "amount", "date", "note"]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'type': forms.Select(attrs={'class': 'form-select'}),
            'wallet': forms.Select(attrs={'class': 'form-select'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '0.00', 'step': '0.01'}),
            'note': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields["wallet"].queryset = Wallet.objects.filter(user=user)
            self.fields["category"].queryset = Category.objects.filter(
                Q(user=user) | Q(user__isnull=True)
            ).order_by('type', 'name_uz')

    def clean(self):
        cleaned_data = super().clean()
        amount = cleaned_data.get("amount")
        wallet = cleaned_data.get("wallet")
        t_type = cleaned_data.get("type")

        if t_type == "expense" and wallet and amount:
            current_balance = wallet.balance

            if self.instance.pk:
                current_balance += self.instance.amount

            if current_balance < amount:
                raise ValidationError(
                    f"Hamyonda mablag' yetarli emas! Mavjud balans: {current_balance}"
                )
        return cleaned_data


