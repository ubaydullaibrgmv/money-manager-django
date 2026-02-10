from django.urls import path
from . import views

app_name = "wallets"

urlpatterns = [
    path('', views.WalletListView.as_view(), name='list'),
    path('<int:pk>/update/', views.WalletUpdateView.as_view(), name='update'),
    path('<int:pk>/delete/', views.WalletDeleteView.as_view(), name='delete'),
    path('admin/users-chat/', views.AdminUserChatView.as_view(), name='admin_users_chat'),
    path('admin/categories/', views.AdminCategoryView.as_view(), name='admin_categories'),
    path('admin/currency/', views.AdminCurrencyView.as_view(), name='admin_currency'),
]