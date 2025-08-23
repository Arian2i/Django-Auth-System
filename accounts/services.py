# accounts/services.py

from django.conf import settings
from django.utils import timezone
from django.core.cache import cache
from datetime import timedelta
import random
import string
from .models import OTPCode, User, LoginAttempt


class OTPService:
    """سرویس مدیریت کدهای تایید یکبار مصرف"""
    
    @staticmethod
    def generate_otp(phone_number, otp_type='register'):
        """تولید و ذخیره کد OTP"""
        
        # بررسی محدودیت زمانی برای درخواست مجدد
        cache_key = f"otp_rate_limit_{phone_number}_{otp_type}"
        if cache.get(cache_key):
            raise ValueError('لطفاً 2 دقیقه منتظر بمانید تا بتوانید کد جدید درخواست کنید')
        
        # حذف کدهای قبلی استفاده نشده
        OTPCode.objects.filter(
            phone_number=phone_number,
            otp_type=otp_type,
            is_used=False
        ).delete()
        
        # تولید کد جدید
        code = ''.join(random.choices(string.digits, k=6))
        expires_at = timezone.now() + timedelta(seconds=settings.OTP_EXPIRY_TIME)
        
        # ذخیره کد در دیتابیس
        otp = OTPCode.objects.create(
            phone_number=phone_number,
            code=code,
            otp_type=otp_type,
            expires_at=expires_at
        )
        
        # تنظیم محدودیت زمانی
        cache.set(cache_key, True, settings.OTP_RATE_LIMIT_TIME)
        
        # چاپ کد در ترمینال (موقتی)
        print(f"\n{'='*50}")
        print(f"📱 کد تایید برای {phone_number}")
        print(f"🔢 کد: {code}")
        print(f"⏰ زمان انقضا: {expires_at}")
        print(f"📋 نوع: {otp.get_otp_type_display()}")
        print(f"{'='*50}\n")
        
        return otp
    
    @staticmethod
    def verify_otp(phone_number, code, otp_type='register'):
        """تایید کد OTP"""
        
        try:
            otp = OTPCode.objects.filter(
                phone_number=phone_number,
                otp_type=otp_type,
                is_used=False
            ).latest('created_at')
        except OTPCode.DoesNotExist:
            raise ValueError('کد تایید یافت نشد')
        
        if otp.is_expired():
            raise ValueError('کد تایید منقضی شده است')
        
        if otp.attempts >= settings.MAX_OTP_ATTEMPTS:
            raise ValueError('تعداد تلاش‌های مجاز تمام شده است')
        
        if otp.code != code:
            otp.increment_attempts()
            remaining = settings.MAX_OTP_ATTEMPTS - otp.attempts
            if remaining > 0:
                raise ValueError(f'کد تایید اشتباه است. {remaining} تلاش دیگر باقی مانده')
            else:
                raise ValueError('کد تایید اشتباه است. تعداد تلاش‌های مجاز تمام شده است')
        
        # علامت‌گذاری کد به عنوان استفاده شده
        otp.mark_as_used()
        
        print(f"\n✅ کد تایید {code} برای {phone_number} با موفقیت تایید شد")
        
        return otp


class AuthenticationService:
    """سرویس احراز هویت"""
    
    @staticmethod
    def register_user(phone_number):
        """ثبت‌نام اولیه کاربر"""
        
        # بررسی وجود کاربر
        if User.objects.filter(phone_number=phone_number).exists():
            user = User.objects.get(phone_number=phone_number)
            if user.is_verified:
                raise ValueError('این شماره تلفن قبلاً ثبت‌نام شده است')
            # اگر کاربر وجود دارد اما تایید نشده، اجازه ارسال مجدد کد
            return user
        
        # ایجاد کاربر جدید
        user = User.objects.create(
            phone_number=phone_number,
            is_active=True,
            is_verified=False
        )
        
        print(f"\n📝 کاربر جدید با شماره {phone_number} ایجاد شد")
        
        return user
    
    @staticmethod
    def complete_registration(user, first_name, last_name, password):
        """تکمیل ثبت‌نام کاربر"""
        
        user.first_name = first_name
        user.last_name = last_name
        user.set_password(password)
        user.profile_completed = True
        user.save()
        
        print(f"\n✅ پروفایل کاربر {user.phone_number} تکمیل شد")
        
        return user
    
    @staticmethod
    def verify_phone_number(phone_number):
        """تایید شماره تلفن کاربر"""
        
        try:
            user = User.objects.get(phone_number=phone_number)
            user.is_verified = True
            user.save()
            
            print(f"\n✅ شماره تلفن {phone_number} تایید شد")
            
            return user
        except User.DoesNotExist:
            raise ValueError('کاربری با این شماره تلفن یافت نشد')
    
    @staticmethod
    def login_user(phone_number, password=None, ip_address=None, user_agent=None):
        """ورود کاربر"""
        
        try:
            user = User.objects.get(phone_number=phone_number)
        except User.DoesNotExist:
            # ثبت تلاش ناموفق
            LoginAttempt.objects.create(
                phone_number=phone_number,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                failure_reason='کاربر یافت نشد'
            )
            raise ValueError('کاربری با این شماره تلفن یافت نشد')
        
        # بررسی فعال بودن حساب
        if not user.is_active:
            LoginAttempt.objects.create(
                phone_number=phone_number,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                failure_reason='حساب غیرفعال'
            )
            raise ValueError('حساب کاربری غیرفعال است')
        
        # بررسی تایید شماره تلفن
        if not user.is_verified:
            LoginAttempt.objects.create(
                phone_number=phone_number,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                failure_reason='شماره تایید نشده'
            )
            raise ValueError('شماره تلفن تایید نشده است')
        
        # در صورت وجود رمز عبور، بررسی آن
        if password:
            if not user.check_password(password):
                LoginAttempt.objects.create(
                    phone_number=phone_number,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    success=False,
                    failure_reason='رمز عبور اشتباه'
                )
                raise ValueError('رمز عبور اشتباه است')
        
        # بروزرسانی زمان آخرین ورود
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])
        
        # ثبت تلاش موفق
        LoginAttempt.objects.create(
            phone_number=phone_number,
            ip_address=ip_address,
            user_agent=user_agent,
            success=True
        )
        
        print(f"\n🎉 کاربر {user.get_full_name()} با موفقیت وارد شد")
        
        return user
    
    @staticmethod
    def reset_password(phone_number, new_password):
        """بازیابی رمز عبور"""
        
        try:
            user = User.objects.get(phone_number=phone_number, is_verified=True)
            user.set_password(new_password)
            user.save()
            
            print(f"\n🔐 رمز عبور کاربر {phone_number} بازیابی شد")
            
            return user
        except User.DoesNotExist:
            raise ValueError('کاربری با این شماره تلفن یافت نشد')


class ProfileService:
    """سرویس مدیریت پروفایل کاربر"""
    
    @staticmethod
    def get_user_profile(user):
        """دریافت اطلاعات پروفایل کاربر"""
        
        # ایجاد پروفایل در صورت عدم وجود
        profile, created = user.profile.get_or_create(user=user)
        
        if created:
            print(f"\n📋 پروفایل جدید برای {user.phone_number} ایجاد شد")
        
        return profile
    
    @staticmethod
    def update_user_profile(user, **data):
        """بروزرسانی اطلاعات پروفایل کاربر"""
        
        # بروزرسانی اطلاعات کاربر
        for field, value in data.items():
            if hasattr(user, field):
                setattr(user, field, value)
        
        user.save()
        
        print(f"\n📝 پروفایل کاربر {user.phone_number} بروزرسانی شد")
        
        return user
    
    @staticmethod
    def change_password(user, old_password, new_password):
        """تغییر رمز عبور کاربر"""
        
        if not user.check_password(old_password):
            raise ValueError('رمز عبور فعلی اشتباه است')
        
        user.set_password(new_password)
        user.save()
        
        print(f"\n🔐 رمز عبور کاربر {user.phone_number} تغییر یافت")
        
        return user


class SecurityService:
    """سرویس امنیتی"""
    
    @staticmethod
    def get_client_ip(request):
        """دریافت IP کلاینت"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    @staticmethod
    def get_user_agent(request):
        """دریافت User Agent کلاینت"""
        return request.META.get('HTTP_USER_AGENT', '')
    
    @staticmethod
    def check_rate_limit(identifier, limit=5, window=300):
        """بررسی محدودیت نرخ درخواست"""
        cache_key = f"rate_limit_{identifier}"
        current_count = cache.get(cache_key, 0)
        
        if current_count >= limit:
            return False
        
        cache.set(cache_key, current_count + 1, window)
        return True
    
    @staticmethod
    def get_failed_login_attempts(phone_number, hours=1):
        """دریافت تعداد تلاش‌های ناموفق ورود"""
        since = timezone.now() - timedelta(hours=hours)
        return LoginAttempt.objects.filter(
            phone_number=phone_number,
            success=False,
            attempt_time__gte=since
        ).count()
    
    @staticmethod
    def is_account_locked(phone_number, max_attempts=5, hours=1):
        """بررسی قفل بودن حساب به دلیل تلاش‌های ناموفق"""
        failed_attempts = SecurityService.get_failed_login_attempts(phone_number, hours)
        return failed_attempts >= max_attempts