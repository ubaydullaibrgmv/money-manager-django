from django.conf import settings
from django.db import models, transaction
from wallets.models import Wallet
from categories.models import Category
from django.core.exceptions import ValidationError
from decimal import Decimal


class Transaction(models.Model):
    TRANSACTION_TYPE_CHOICES = (
        ("income", "Kirim (Income)"),
        ("expense", "Chiqim (Expense)"),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="transactions")
    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name="transactions")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True)
    type = models.CharField(max_length=15, choices=TRANSACTION_TYPE_CHOICES)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    note = models.TextField(blank=True)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.pk:
                old = Transaction.objects.select_for_update().get(pk=self.pk)
                if old.type == 'income':
                    old.wallet.balance -= old.amount
                else:
                    old.wallet.balance += old.amount
                old.wallet.save()

            self.wallet.refresh_from_db()
            if self.type == 'expense':
                if self.wallet.balance < self.amount:
                    raise ValidationError("Mablag' yetarli emas!")
                self.wallet.balance -= self.amount
            else:
                self.wallet.balance += self.amount

            self.wallet.save()
            super().save(*args, **kwargs)


class Transfer(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    from_wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name="sent_transfers")
    to_wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name="received_transfers")
    amount_sent = models.DecimalField(max_digits=14, decimal_places=2)
    amount_received = models.DecimalField(max_digits=14, decimal_places=2)
    exchange_rate = models.DecimalField(max_digits=18, decimal_places=10, default=1.0)
    note = models.TextField(blank=True)
    date = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if not self.pk:
                self.from_wallet.refresh_from_db()
                if self.from_wallet.balance < self.amount_sent:
                    raise ValidationError("Mablag' yetarli emas!")
                self.from_wallet.balance -= self.amount_sent
                self.to_wallet.balance += self.amount_received

                self.from_wallet.save()
                self.to_wallet.save()
            super().save(*args, **kwargs)


class CurrencyRate(models.Model):
    from_currency = models.CharField(max_length=3)
    to_currency = models.CharField(max_length=3)
    rate = models.DecimalField(max_digits=18, decimal_places=10)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('from_currency', 'to_currency')