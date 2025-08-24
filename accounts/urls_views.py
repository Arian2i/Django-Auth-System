from django.urls import path
from . import frontend_views

urlpatterns = [
    path('login/', frontend_views.login_view, name='login'),
    path('login/otp/', frontend_views.login_otp_view, name='login_otp'),
    path('register/', frontend_views.register_view, name='register'),
    path('profile/', frontend_views.profile_view, name='profile'),
    path('profile/update/', frontend_views.update_profile_view, name='update_profile'),
    path('change-password/', frontend_views.change_password_view, name='change_password'),
]
