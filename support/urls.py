from django.urls import path
from . import views

app_name = 'support'

urlpatterns = [
    path('chat/', views.support_chat, name='support_chat'),
    path('send/', views.send_message_user, name='send_message_user'),
    path('admin/chat/<int:conversation_id>/', views.admin_chat_detail, name='admin_chat_detail'),
    path('admin/list/', views.admin_conversations, name='admin_conversations'),
    path('admin/chat/<int:pk>/', views.admin_chat_detail, name='admin_chat'),
    path('admin/reply/<int:pk>/', views.send_message_admin, name='send_message_admin'),
]