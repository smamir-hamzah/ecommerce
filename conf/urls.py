
from django.contrib import admin
from django.urls import path,include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('payment/',include('payment.urls')),
    path('login/',include('login_view.urls')),
    path('signup/',include('singup_log.urls')),
    path('product/',include('product.urls')),
    path('user/',include('user_data.urls')),
    path('otp/',include('otp_verify.urls')),
    path('',include('email_data.urls')),
    path('cart/',include('cart_storage.urls')),
    path('review/',include('review.urls')),
       
]
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)