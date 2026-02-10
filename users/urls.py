from django.urls import path
from . import views
from .views import profile_settings

app_name = 'users'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('list/', views.admin_user_list, name='list'),
    path('delete/<int:pk>/', views.admin_user_delete, name='delete'),
    path('settings/', profile_settings, name='profile_settings'),
]