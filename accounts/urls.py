from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    SendOTPView, VerifyOTPView, CompleteProfileView,
    PasswordLoginView, ResetPasswordView, UserProfileView,
    UpdateProfileView, ChangePasswordView, LogoutView, UserStatsView
)

app_name = 'accounts'

urlpatterns = [
    # ثبت‌نام و تایید
    path('send-otp/', SendOTPView.as_view(), name='send_otp'),
    path('verify-otp/', VerifyOTPView.as_view(), name='verify_otp'),
    path('complete-profile/', CompleteProfileView.as_view(), name='complete_profile'),
    
    # ورود
    path('login/', PasswordLoginView.as_view(), name='password_login'),
    
    # بازیابی رمز عبور
    path('reset-password/', ResetPasswordView.as_view(), name='reset_password'),
    
    # مدیریت پروفایل
    path('profile/', UserProfileView.as_view(), name='user_profile'),
    path('profile/update/', UpdateProfileView.as_view(), name='update_profile'),
    path('profile/change-password/', ChangePasswordView.as_view(), name='change_password'),
    path('profile/stats/', UserStatsView.as_view(), name='user_stats'),
    
    # خروج و مدیریت توکن
    path('logout/', LogoutView.as_view(), name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]