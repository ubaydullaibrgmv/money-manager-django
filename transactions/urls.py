from django.urls import path
from . import views

app_name = 'transactions'

urlpatterns = [
    path('', views.TransactionListView.as_view(), name='transaction_list'),

    # TRANZAKSIYANI TAHRIRLASH UCHUN:
    path('<int:pk>/update/', views.TransactionUpdateView.as_view(), name='transaction_update'),

    # TRANZAKSIYANI O'CHIRISH UCHUN (ixtiyoriy):
    path('<int:pk>/delete/', views.TransactionDeleteView.as_view(), name='transaction_delete'),

    path('transfer/', views.TransferView.as_view(), name='transfer_list'),
    path('rates/', views.CurrencyRateListView.as_view(), name='currency_rates'),
]
