# accounts/models.py

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.core.validators import RegexValidator
from django.utils import timezone
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.hashers import make_password
import random
import string


class UserManager(BaseUserManager):
    """مدیر سفارشی برای مدل کاربر"""
    
    def create_user(self, phone_number, password=None, **extra_fields):
        """ایجاد کاربر عادی"""
        if not phone_number:
            raise ValueError('شماره تلفن اجباری است')
        
        user = self.model(phone_number=phone_number, **extra_fields)
        if password:
            user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, phone_number, password=None, **extra_fields):
        """ایجاد کاربر ادمین"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_verified', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('کاربر ادمین باید is_staff=True داشته باشد')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('کاربر ادمین باید is_superuser=True داشته باشد')
        
        return self.create_user(phone_number, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """مدل سفارشی کاربر با احراز هویت شماره تلفن"""
    
    phone_regex = RegexValidator(
        regex=r'^09\d{9}$',
        message="شماره تلفن باید به فرمت 09123456789 باشد"
    )
    
    phone_number = models.CharField(
        'شماره تلفن',
        max_length=11,
        unique=True,
        validators=[phone_regex],
        help_text='شماره تلفن همراه به فرمت 09123456789'
    )
    
    first_name = models.CharField(
        'نام',
        max_length=50,
        blank=True,
        null=True
    )
    
    last_name = models.CharField(
        'نام خانوادگی',
        max_length=50,
        blank=True,
        null=True
    )
    
    email = models.EmailField(
        'ایمیل',
        blank=True,
        null=True,
        unique=True
    )
    
    address = models.TextField(
        'آدرس',
        blank=True,
        null=True
    )
    
    is_active = models.BooleanField(
        'فعال',
        default=True,
        help_text='مشخص می‌کند کاربر فعال است یا خیر'
    )
    
    is_staff = models.BooleanField(
        'کارمند',
        default=False,
        help_text='مشخص می‌کند کاربر به پنل ادمین دسترسی دارد یا خیر'
    )
    
    is_verified = models.BooleanField(
        'تایید شده',
        default=False,
        help_text='مشخص می‌کند شماره تلفن کاربر تایید شده است یا خیر'
    )
    
    profile_completed = models.BooleanField(
        'پروفایل تکمیل شده',
        default=False,
        help_text='مشخص می‌کند پروفایل کاربر تکمیل شده است یا خیر'
    )
    
    date_joined = models.DateTimeField(
        'تاریخ عضویت',
        default=timezone.now
    )
    
    last_login = models.DateTimeField(
        'آخرین ورود',
        blank=True,
        null=True
    )
    
    objects = UserManager()
    
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = []
    
    class Meta:
        verbose_name = 'کاربر'
        verbose_name_plural = 'کاربران'
        db_table = 'users'
    
    def __str__(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.phone_number
    
    def get_full_name(self):
        """نام کامل کاربر"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}".strip()
        return self.phone_number
    
    def get_short_name(self):
        """نام کوتاه کاربر"""
        return self.first_name or self.phone_number
    
    @property
    def is_profile_complete(self):
        """بررسی تکمیل بودن پروفایل"""
        return bool(
            self.first_name and 
            self.last_name and 
            self.password and
            self.is_verified
        )


class OTPCode(models.Model):
    """مدل کد تایید یکبار مصرف"""
    
    TYPE_CHOICES = [
        ('register', 'ثبت‌نام'),
        ('login', 'ورود'),
        ('password_reset', 'بازیابی رمز عبور'),
    ]
    
    phone_number = models.CharField(
        'شماره تلفن',
        max_length=11,
        validators=[User.phone_regex]
    )
    
    code = models.CharField(
        'کد تایید',
        max_length=6
    )
    
    otp_type = models.CharField(
        'نوع کد',
        max_length=20,
        choices=TYPE_CHOICES,
        default='register'
    )
    
    is_used = models.BooleanField(
        'استفاده شده',
        default=False
    )
    
    attempts = models.PositiveSmallIntegerField(
        'تعداد تلاش',
        default=0
    )
    
    created_at = models.DateTimeField(
        'زمان ایجاد',
        auto_now_add=True
    )
    
    expires_at = models.DateTimeField(
        'زمان انقضا'
    )
    
    class Meta:
        verbose_name = 'کد تایید'
        verbose_name_plural = 'کدهای تایید'
        db_table = 'otp_codes'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.phone_number} - {self.code} - {self.get_otp_type_display()}"
    
    @staticmethod
    def generate_code():
        """تولید کد 6 رقمی تصادفی"""
        return ''.join(random.choices(string.digits, k=6))
    
    def is_expired(self):
        """بررسی منقضی شدن کد"""
        return timezone.now() > self.expires_at
    
    def is_valid(self):
        """بررسی معتبر بودن کد"""
        return not self.is_used and not self.is_expired()
    
    def mark_as_used(self):
        """علامت‌گذاری کد به عنوان استفاده شده"""
        self.is_used = True
        self.save(update_fields=['is_used'])
    
    def increment_attempts(self):
        """افزایش تعداد تلاش"""
        self.attempts += 1
        self.save(update_fields=['attempts'])
    
    @property
    def remaining_time(self):
        """زمان باقی‌مانده تا انقضا (به ثانیه)"""
        if self.is_expired():
            return 0
        return int((self.expires_at - timezone.now()).total_seconds())


class LoginAttempt(models.Model):
    """مدل برای ردیابی تلاش‌های ورود"""
    
    phone_number = models.CharField(
        'شماره تلفن',
        max_length=11,
        validators=[User.phone_regex]
    )
    
    ip_address = models.GenericIPAddressField(
        'آدرس IP',
        null=True,
        blank=True
    )
    
    user_agent = models.TextField(
        'User Agent',
        blank=True,
        null=True
    )
    
    success = models.BooleanField(
        'موفقیت‌آمیز',
        default=False
    )
    
    attempt_time = models.DateTimeField(
        'زمان تلاش',
        auto_now_add=True
    )
    
    failure_reason = models.CharField(
        'دلیل شکست',
        max_length=100,
        blank=True,
        null=True
    )
    
    class Meta:
        verbose_name = 'تلاش ورود'
        verbose_name_plural = 'تلاش‌های ورود'
        db_table = 'login_attempts'
        ordering = ['-attempt_time']
    
    def __str__(self):
        status = 'موفق' if self.success else 'ناموفق'
        return f"{self.phone_number} - {status} - {self.attempt_time}"


class UserProfile(models.Model):
    """مدل اطلاعات تکمیلی پروفایل کاربر"""
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='کاربر'
    )
    
    avatar = models.ImageField(
        'تصویر پروفایل',
        upload_to='avatars/',
        blank=True,
        null=True
    )
    
    birth_date = models.DateField(
        'تاریخ تولد',
        blank=True,
        null=True
    )
    
    gender = models.CharField(
        'جنسیت',
        max_length=10,
        choices=[
            ('male', 'مرد'),
            ('female', 'زن'),
        ],
        blank=True,
        null=True
    )
    
    national_code = models.CharField(
        'کد ملی',
        max_length=10,
        blank=True,
        null=True,
        unique=True
    )
    
    city = models.CharField(
        'شهر',
        max_length=100,
        blank=True,
        null=True
    )
    
    postal_code = models.CharField(
        'کد پستی',
        max_length=10,
        blank=True,
        null=True
    )
    
    created_at = models.DateTimeField(
        'زمان ایجاد',
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        'زمان بروزرسانی',
        auto_now=True
    )
    
    class Meta:
        verbose_name = 'پروفایل کاربر'
        verbose_name_plural = 'پروفایل‌های کاربر'
        db_table = 'user_profiles'
    
    def __str__(self):
        return f"پروفایل {self.user}"

