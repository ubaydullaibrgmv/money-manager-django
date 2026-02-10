from django import forms
from django.db.models import Q

from transactions.models import Transaction
from wallets.models import Wallet
from categories.models import Category


class WalletForm(forms.ModelForm):
    class Meta:
        model = Wallet
        fields = ["name", "wallet_type", "currency"]


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ["wallet", "category", "type", "amount", "date", "note"]

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields["wallet"].queryset = Wallet.objects.filter(user=user)
            self.fields["category"].queryset = Category.objects.filter(Q(user__isnull=True) , Q(user=user))

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if Wallet.objects.filter(name=name).exists():
            raise forms.ValidationError("This wallet name is already used.")
        return name
