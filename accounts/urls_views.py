from django.urls import path
from . import frontend_views

urlpatterns = [
    path('login/', frontend_views.login_view, name='login'),
    path('', frontend_views.login_otp_view, name='login_otp'),
    
]
