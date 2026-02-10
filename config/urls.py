from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect


def root_redirect(request):
    if request.user.is_authenticated:
        return redirect('wallets:list')
    return redirect('users:login')

urlpatterns = [
    path('', root_redirect, name='home'),
    path('admin/', admin.site.urls),
    path('i18n/', include('django.conf.urls.i18n')),
    path('users/', include('users.urls', namespace='users')),
    path('categories/', include('categories.urls', namespace='categories')),
    path('wallets/', include('wallets.urls', namespace='wallets')),
    path('dashboard/', include('dashboard.urls', namespace='dashboard')),
    path('support/', include('support.urls', namespace='support')),
    path('transactions/', include('transactions.urls', namespace='transactions')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)