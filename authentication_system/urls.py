from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts.frontend_views import frontend_auth, api_docs

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('', frontend_auth, name='frontend_auth'),  # صفحه اصلی فرانت‌اند
    path('auth/', include('accounts.urls_views') ),
    path('docs/', api_docs, name='api_docs'),  # مستندات API
]

# برای نمایش فایل‌های استاتیک در حالت DEBUG
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
