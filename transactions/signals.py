# from django.db.models.signals import post_save, post_delete
# from django.dispatch import receiver
# from .models import Transaction
#
# @receiver(post_save, sender=Transaction)
# def update_wallet_balance_on_save(sender, instance, created, **kwargs):
#     # Faqat yangi tranzaksiya yaratilganda ishlaydi
#     if created:
#         wallet = instance.wallet
#         if instance.type in ["income", "transaction_in"]:
#             wallet.balance += instance.amount
#         elif instance.type in ["expense", "transaction_out"]:
#             wallet.balance -= instance.amount
#         wallet.save()
#
# @receiver(post_delete, sender=Transaction)
# def update_wallet_balance_on_delete(sender, instance, **kwargs):
#     # Tranzaksiya o'chirilganda balansni qaytaradi
#     wallet = instance.wallet
#     if instance.type in ["income", "transaction_in"]:
#         wallet.balance -= instance.amount
#     elif instance.type in ["expense", "transaction_out"]:
#         wallet.balance += instance.amount
#     wallet.save()