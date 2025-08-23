# accounts/views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.core.cache import cache
from .serializers import (
    PhoneNumberSerializer, SendOTPSerializer, VerifyOTPSerializer,
    CompleteProfileSerializer, PasswordLoginSerializer, ResetPasswordSerializer,
    UserProfileSerializer, UpdateProfileSerializer, ChangePasswordSerializer,
    UserProfileDetailSerializer
)
from .services import OTPService, AuthenticationService, ProfileService, SecurityService
from .models import User, UserProfile

User = get_user_model()


class BaseAPIView(APIView):
    """کلاس پایه برای APIها"""
    
    def get_client_info(self):
        """دریافت اطلاعات کلاینت"""
        return {
            'ip_address': SecurityService.get_client_ip(self.request),
            'user_agent': SecurityService.get_user_agent(self.request)
        }
    
    def error_response(self, message, status_code=status.HTTP_400_BAD_REQUEST):
        """پاسخ خطا"""
        return Response({
            'success': False,
            'message': message,
            'data': None
        }, status=status_code)
    
    def success_response(self, message, data=None, status_code=status.HTTP_200_OK):
        """پاسخ موفقیت‌آمیز"""
        return Response({
            'success': True,
            'message': message,
            'data': data
        }, status=status_code)


@method_decorator(csrf_exempt, name='dispatch')
class SendOTPView(BaseAPIView):
    """ارسال کد تایید"""
    
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = SendOTPSerializer(data=request.data)
        
        if not serializer.is_valid():
            return self.error_response(
                'اطلاعات ارسالی نامعتبر است',
                status.HTTP_422_UNPROCESSABLE_ENTITY
            )
        
        phone_number = serializer.validated_data['phone_number']
        otp_type = serializer.validated_data.get('otp_type', 'register')
        client_info = self.get_client_info()
        
        # بررسی محدودیت نرخ درخواست
        if not SecurityService.check_rate_limit(f"otp_{phone_number}", 3, 300):
            return self.error_response(
                'تعداد درخواست‌های شما بیش از حد مجاز است. لطفاً 5 دقیقه دیگر تلاش کنید',
                status.HTTP_429_TOO_MANY_REQUESTS
            )
        
        try:
            # بررسی نوع درخواست
            if otp_type == 'register':
                # برای ثبت‌نام، کاربر را ایجاد یا دریافت کن
                user = AuthenticationService.register_user(phone_number)
                
            elif otp_type == 'login':
                # برای ورود، بررسی وجود کاربر
                try:
                    user = User.objects.get(phone_number=phone_number, is_verified=True)
                except User.DoesNotExist:
                    return self.error_response('کاربری با این شماره تلفن یافت نشد')
                
            elif otp_type == 'password_reset':
                # برای بازیابی رمز عبور، بررسی وجود کاربر تایید شده
                try:
                    user = User.objects.get(phone_number=phone_number, is_verified=True)
                except User.DoesNotExist:
                    return self.error_response('کاربری با این شماره تلفن یافت نشد')
            
            # تولید و ارسال کد OTP
            otp = OTPService.generate_otp(phone_number, otp_type)
            
            return self.success_response(
                'کد تایید با موفقیت ارسال شد',
                {
                    'phone_number': phone_number,
                    'expires_in': otp.remaining_time,
                    'otp_type': otp_type
                },
                status.HTTP_201_CREATED
            )
            
        except ValueError as e:
            return self.error_response(str(e))
        except Exception as e:
            return self.error_response(
                'خطایی در ارسال کد تایید رخ داد. لطفاً مجدداً تلاش کنید',
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class VerifyOTPView(BaseAPIView):
    """تایید کد OTP"""
    
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response({
                'success': False,
                'message': 'اطلاعات ارسالی نامعتبر است',
                'errors': serializer.errors,
                'data': None
            }, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        phone_number = serializer.validated_data['phone_number']
        code = serializer.validated_data['code']
        otp_type = serializer.validated_data.get('otp_type', 'register')
        
        try:
            # تایید کد OTP
            otp = OTPService.verify_otp(phone_number, code, otp_type)
            
            # بر اساس نوع OTP عمل مناسب انجام دهید
            if otp_type == 'register':
                user = AuthenticationService.verify_phone_number(phone_number)
                
                return self.success_response(
                    'شماره تلفن با موفقیت تایید شد. اکنون پروفایل خود را تکمیل کنید',
                    {
                        'phone_number': phone_number,
                        'is_verified': True,
                        'profile_completed': user.profile_completed,
                        'next_step': 'complete_profile' if not user.profile_completed else 'login'
                    }
                )
                
            elif otp_type == 'login':
                user = User.objects.get(phone_number=phone_number)
                client_info = self.get_client_info()
                
                # ورود کاربر
                AuthenticationService.login_user(
                    phone_number, 
                    ip_address=client_info['ip_address'],
                    user_agent=client_info['user_agent']
                )
                
                # تولید JWT Token
                refresh = RefreshToken.for_user(user)
                access_token = refresh.access_token
                
                return self.success_response(
                    'ورود با موفقیت انجام شد',
                    {
                        'user': UserProfileSerializer(user).data,
                        'tokens': {
                            'access': str(access_token),
                            'refresh': str(refresh)
                        }
                    }
                )
                
            elif otp_type == 'password_reset':
                return self.success_response(
                    'کد تایید شد. اکنون رمز عبور جدید خود را تنظیم کنید',
                    {
                        'phone_number': phone_number,
                        'verified': True,
                        'next_step': 'reset_password'
                    }
                )
            
        except ValueError as e:
            return self.error_response(str(e))
        except Exception as e:
            return self.error_response(
                'خطایی در تایید کد رخ داد. لطفاً مجدداً تلاش کنید',
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class CompleteProfileView(BaseAPIView):
    """تکمیل پروفایل پس از ثبت‌نام"""
    
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = CompleteProfileSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response({
                'success': False,
                'message': 'اطلاعات ارسالی نامعتبر است',
                'errors': serializer.errors,
                'data': None
            }, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        # دریافت شماره تلفن از session یا request
        phone_number = request.data.get('phone_number')
        if not phone_number:
            return self.error_response('شماره تلفن اجباری است')
        
        try:
            # بررسی وجود کاربر تایید شده
            user = User.objects.get(phone_number=phone_number, is_verified=True)
            
            if user.profile_completed:
                return self.error_response('پروفایل قبلاً تکمیل شده است')
            
            # تکمیل پروفایل
            user = AuthenticationService.complete_registration(
                user,
                serializer.validated_data['first_name'],
                serializer.validated_data['last_name'],
                serializer.validated_data['password']
            )
            
            # تولید JWT Token
            refresh = RefreshToken.for_user(user)
            access_token = refresh.access_token
            
            return self.success_response(
                'پروفایل با موفقیت تکمیل شد و وارد سیستم شدید',
                {
                    'user': UserProfileSerializer(user).data,
                    'tokens': {
                        'access': str(access_token),
                        'refresh': str(refresh)
                    }
                },
                status.HTTP_201_CREATED
            )
            
        except User.DoesNotExist:
            return self.error_response('کاربری با این شماره تلفن یافت نشد یا تایید نشده است')
        except Exception as e:
            return self.error_response(
                'خطایی در تکمیل پروفایل رخ داد. لطفاً مجدداً تلاش کنید',
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class PasswordLoginView(BaseAPIView):
    """ورود با رمز عبور"""
    
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = PasswordLoginSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response({
                'success': False,
                'message': 'اطلاعات ورود نامعتبر است',
                'errors': serializer.errors,
                'data': None
            }, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        phone_number = serializer.validated_data['phone_number']
        password = serializer.validated_data['password']
        client_info = self.get_client_info()
        
        # بررسی قفل بودن حساب
        if SecurityService.is_account_locked(phone_number):
            return self.error_response(
                'حساب شما به دلیل تلاش‌های ناموفق متعدد موقتاً قفل شده است. یک ساعت دیگر تلاش کنید',
                status.HTTP_423_LOCKED
            )
        
        try:
            # ورود کاربر
            user = AuthenticationService.login_user(
                phone_number, 
                password,
                client_info['ip_address'],
                client_info['user_agent']
            )
            
            # تولید JWT Token
            refresh = RefreshToken.for_user(user)
            access_token = refresh.access_token
            
            return self.success_response(
                'ورود با موفقیت انجام شد',
                {
                    'user': UserProfileSerializer(user).data,
                    'tokens': {
                        'access': str(access_token),
                        'refresh': str(refresh)
                    }
                }
            )
            
        except ValueError as e:
            return self.error_response(str(e), status.HTTP_401_UNAUTHORIZED)
        except Exception as e:
            return self.error_response(
                'خطایی در ورود رخ داد. لطفاً مجدداً تلاش کنید',
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class ResetPasswordView(BaseAPIView):
    """بازیابی رمز عبور"""
    
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        # دو مرحله: ارسال OTP و تنظیم رمز جدید
        
        # مرحله 1: ارسال کد تایید (شماره تلفن)
        if 'phone_number' in request.data and 'password' not in request.data:
            phone_serializer = PhoneNumberSerializer(data=request.data)
            
            if not phone_serializer.is_valid():
                return self.error_response(
                    'شماره تلفن نامعتبر است',
                    status.HTTP_422_UNPROCESSABLE_ENTITY
                )
            
            phone_number = phone_serializer.validated_data['phone_number']
            
            try:
                # بررسی وجود کاربر
                user = User.objects.get(phone_number=phone_number, is_verified=True)
                
                # ارسال کد OTP
                otp = OTPService.generate_otp(phone_number, 'password_reset')
                
                return self.success_response(
                    'کد تایید برای بازیابی رمز عبور ارسال شد',
                    {
                        'phone_number': phone_number,
                        'expires_in': otp.remaining_time
                    }
                )
                
            except User.DoesNotExist:
                return self.error_response('کاربری با این شماره تلفن یافت نشد')
            except ValueError as e:
                return self.error_response(str(e))
        
        # مرحله 2: تنظیم رمز جدید (شماره تلفن + کد + رمز جدید)
        elif all(key in request.data for key in ['phone_number', 'code', 'password']):
            verify_serializer = VerifyOTPSerializer(data={
                'phone_number': request.data['phone_number'],
                'code': request.data['code'],
                'otp_type': 'password_reset'
            })
            
            password_serializer = ResetPasswordSerializer(data=request.data)
            
            if not verify_serializer.is_valid():
                return Response({
                    'success': False,
                    'message': 'کد تایید نامعتبر است',
                    'errors': verify_serializer.errors,
                    'data': None
                }, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
            
            if not password_serializer.is_valid():
                return Response({
                    'success': False,
                    'message': 'رمز عبور نامعتبر است',
                    'errors': password_serializer.errors,
                    'data': None
                }, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
            
            try:
                phone_number = verify_serializer.validated_data['phone_number']
                code = verify_serializer.validated_data['code']
                new_password = password_serializer.validated_data['password']
                
                # تایید کد OTP
                OTPService.verify_otp(phone_number, code, 'password_reset')
                
                # تنظیم رمز جدید
                user = AuthenticationService.reset_password(phone_number, new_password)
                
                return self.success_response(
                    'رمز عبور با موفقیت تغییر یافت. اکنون می‌توانید با رمز جدید وارد شوید',
                    {
                        'phone_number': phone_number,
                        'password_changed': True
                    }
                )
                
            except ValueError as e:
                return self.error_response(str(e))
            except Exception as e:
                return self.error_response(
                    'خطایی در تغییر رمز عبور رخ داد. لطفاً مجدداً تلاش کنید',
                    status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        else:
            return self.error_response(
                'اطلاعات ارسالی ناکامل است',
                status.HTTP_422_UNPROCESSABLE_ENTITY
            )


class UserProfileView(BaseAPIView):
    """نمایش پروفایل کاربر"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """دریافت اطلاعات پروفایل کاربر"""
        try:
            user = request.user
            profile = ProfileService.get_user_profile(user)
            
            user_data = UserProfileSerializer(user).data
            profile_data = UserProfileDetailSerializer(profile).data
            
            return self.success_response(
                'اطلاعات پروفایل با موفقیت دریافت شد',
                {
                    'user': user_data,
                    'profile': profile_data
                }
            )
            
        except Exception as e:
            return self.error_response(
                'خطایی در دریافت اطلاعات پروفایل رخ داد',
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class UpdateProfileView(BaseAPIView):
    """ویرایش پروفایل کاربر"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def put(self, request):
        """ویرایش اطلاعات کاربر"""
        serializer = UpdateProfileSerializer(request.user, data=request.data, partial=True)
        
        if not serializer.is_valid():
            return Response({
                'success': False,
                'message': 'اطلاعات ارسالی نامعتبر است',
                'errors': serializer.errors,
                'data': None
            }, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        try:
            user = serializer.save()
            
            return self.success_response(
                'اطلاعات پروفایل با موفقیت بروزرسانی شد',
                UserProfileSerializer(user).data
            )
            
        except Exception as e:
            return self.error_response(
                'خطایی در بروزرسانی پروفایل رخ داد',
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ChangePasswordView(BaseAPIView):
    """تغییر رمز عبور"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        
        if not serializer.is_valid():
            return Response({
                'success': False,
                'message': 'اطلاعات ارسالی نامعتبر است',
                'errors': serializer.errors,
                'data': None
            }, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        try:
            old_password = serializer.validated_data['old_password']
            new_password = serializer.validated_data['new_password']
            
            user = ProfileService.change_password(request.user, old_password, new_password)
            
            return self.success_response(
                'رمز عبور با موفقیت تغییر یافت',
                {
                    'password_changed': True,
                    'message': 'لطفاً مجدداً وارد سیستم شوید'
                }
            )
            
        except ValueError as e:
            return self.error_response(str(e), status.HTTP_401_UNAUTHORIZED)
        except Exception as e:
            return self.error_response(
                'خطایی در تغییر رمز عبور رخ داد',
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class LogoutView(BaseAPIView):
    """خروج از سیستم"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
                
                return self.success_response(
                    'با موفقیت از سیستم خارج شدید',
                    {'logged_out': True}
                )
            else:
                return self.success_response(
                    'از سیستم خارج شدید',
                    {'logged_out': True}
                )
                
        except Exception as e:
            return self.success_response(
                'از سیستم خارج شدید',
                {'logged_out': True}
            )


class UserStatsView(BaseAPIView):
    """آمار کاربر"""
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """دریافت آمار کاربر"""
        try:
            user = request.user
            
            # آخرین تلاش‌های ورود
            recent_logins = user.loginattempt_set.filter(success=True).order_by('-attempt_time')[:5]
            
            stats = {
                'user_info': {
                    'phone_number': user.phone_number,
                    'full_name': user.get_full_name(),
                    'date_joined': user.date_joined,
                    'last_login': user.last_login,
                    'is_verified': user.is_verified,
                    'profile_completed': user.profile_completed,
                },
                'recent_logins': [
                    {
                        'time': login.attempt_time,
                        'ip_address': login.ip_address,
                        'success': login.success
                    } for login in recent_logins
                ],
                'security_info': {
                    'account_locked': SecurityService.is_account_locked(user.phone_number),
                    'failed_attempts_today': SecurityService.get_failed_login_attempts(user.phone_number, 24)
                }
            }
            
            return self.success_response(
                'آمار کاربر با موفقیت دریافت شد',
                stats
            )
            
        except Exception as e:
            return self.error_response(
                'خطایی در دریافت آمار رخ داد',
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )