# accounts/serializers.py

from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import User, OTPCode, UserProfile
import re


class PhoneNumberSerializer(serializers.Serializer):
    """سریالایزر برای شماره تلفن"""
    
    phone_number = serializers.CharField(
        max_length=11,
        min_length=11,
        error_messages={
            'required': 'شماره تلفن اجباری است',
            'max_length': 'شماره تلفن باید 11 رقم باشد',
            'min_length': 'شماره تلفن باید 11 رقم باشد',
        }
    )
    
    def validate_phone_number(self, value):
        """اعتبارسنجی شماره تلفن"""
        if not re.match(r"^09\d{9}$", value):
            raise serializers.ValidationError('شماره تلفن باید به فرمت 09123456789 باشد')
        return value


class SendOTPSerializer(PhoneNumberSerializer):
    """سریالایزر برای ارسال کد تایید"""
    
    otp_type = serializers.ChoiceField(
        choices=['register', 'login', 'password_reset'],
        default='register',
        error_messages={
            'invalid_choice': 'نوع کد تایید نامعتبر است',
        }
    )


class VerifyOTPSerializer(PhoneNumberSerializer):
    """سریالایزر برای تایید کد OTP"""
    
    code = serializers.CharField(
        max_length=6,
        min_length=6,
        error_messages={
            'required': 'کد تایید اجباری است',
            'max_length': 'کد تایید باید 6 رقم باشد',
            'min_length': 'کد تایید باید 6 رقم باشد',
        }
    )
    
    otp_type = serializers.ChoiceField(
        choices=['register', 'login', 'password_reset'],
        default='register'
    )
    
    def validate_code(self, value):
        """اعتبارسنجی کد تایید"""
        if not value.isdigit():
            raise serializers.ValidationError('کد تایید باید فقط شامل عدد باشد')
        return value
    
    def validate(self, attrs):
        """اعتبارسنجی کلی"""
        phone_number = attrs.get('phone_number')
        code = attrs.get('code')
        otp_type = attrs.get('otp_type')
        
        try:
            otp = OTPCode.objects.filter(
                phone_number=phone_number,
                otp_type=otp_type,
                is_used=False
            ).latest('created_at')
            
        except OTPCode.DoesNotExist:
            raise serializers.ValidationError({
                'code': 'کد تایید یافت نشد یا منقضی شده است'
            })
        
        # بررسی انقضا
        if otp.is_expired():
            raise serializers.ValidationError({
                'code': 'کد تایید منقضی شده است'
            })
        
        # بررسی تعداد تلاش
        if otp.attempts >= 3:
            raise serializers.ValidationError({
                'code': 'تعداد تلاش‌های مجاز تمام شده است. کد جدید درخواست کنید'
            })
        
        # بررسی صحت کد
        if otp.code != code:
            otp.increment_attempts()
            remaining_attempts = 3 - otp.attempts
            if remaining_attempts > 0:
                raise serializers.ValidationError({
                    'code': f'کد تایید اشتباه است. {remaining_attempts} تلاش دیگر باقی مانده'
                })
            else:
                raise serializers.ValidationError({
                    'code': 'کد تایید اشتباه است. تعداد تلاش‌های مجاز تمام شده است'
                })
        
        attrs['otp_instance'] = otp
        return attrs


class CompleteProfileSerializer(serializers.Serializer):
    """سریالایزر برای تکمیل پروفایل پس از ثبت‌نام"""
    
    first_name = serializers.CharField(
        max_length=50,
        error_messages={
            'required': 'نام اجباری است',
            'max_length': 'نام نمی‌تواند بیشتر از 50 کاراکتر باشد',
        }
    )
    
    last_name = serializers.CharField(
        max_length=50,
        error_messages={
            'required': 'نام خانوادگی اجباری است',
            'max_length': 'نام خانوادگی نمی‌تواند بیشتر از 50 کاراکتر باشد',
        }
    )
    
    password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        error_messages={
            'required': 'رمز عبور اجباری است',
        }
    )
    
    password_confirm = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        error_messages={
            'required': 'تکرار رمز عبور اجباری است',
        }
    )
    
    def validate_first_name(self, value):
        """اعتبارسنجی نام"""
        if not value.strip():
            raise serializers.ValidationError('نام نمی‌تواند خالی باشد')
        if not re.match(r'^[آ-یa-zA-Z\s]+$', value):
            raise serializers.ValidationError('نام فقط می‌تواند شامل حروف فارسی و انگلیسی باشد')
        return value.strip()
    
    def validate_last_name(self, value):
        """اعتبارسنجی نام خانوادگی"""
        if not value.strip():
            raise serializers.ValidationError('نام خانوادگی نمی‌تواند خالی باشد')
        if not re.match(r'^[آ-یa-zA-Z\s]+$', value):
            raise serializers.ValidationError('نام خانوادگی فقط می‌تواند شامل حروف فارسی و انگلیسی باشد')
        return value.strip()
    
    def validate_password(self, value):
        """اعتبارسنجی رمز عبور"""
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value
    
    def validate(self, attrs):
        """بررسی تطابق رمز عبور"""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': 'رمز عبور و تکرار آن باید یکسان باشند'
            })
        return attrs


class PasswordLoginSerializer(serializers.Serializer):
    """سریالایزر برای ورود با رمز عبور"""
    
    phone_number = serializers.CharField(
        max_length=11,
        min_length=11
    )
    
    password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate_phone_number(self, value):
        """اعتبارسنجی شماره تلفن"""
        if not re.match(r'^09\d{9}$', value):
            raise serializers.ValidationError('شماره تلفن باید به فرمت 09123456789 باشد')
        return value
    
    def validate(self, attrs):
        """اعتبارسنجی اطلاعات ورود"""
        phone_number = attrs.get('phone_number')
        password = attrs.get('password')
        
        if not phone_number or not password:
            raise serializers.ValidationError('شماره تلفن و رمز عبور اجباری هستند')
        
        # بررسی وجود کاربر
        try:
            user = User.objects.get(phone_number=phone_number)
        except User.DoesNotExist:
            raise serializers.ValidationError({
                'phone_number': 'کاربری با این شماره تلفن یافت نشد'
            })
        
        # بررسی فعال بودن کاربر
        if not user.is_active:
            raise serializers.ValidationError('حساب کاربری غیرفعال است')
        
        # بررسی تایید شماره تلفن
        if not user.is_verified:
            raise serializers.ValidationError('شماره تلفن تایید نشده است')
        
        # بررسی رمز عبور
        if not user.check_password(password):
            raise serializers.ValidationError({
                'password': 'رمز عبور اشتباه است'
            })
        
        attrs['user'] = user
        return attrs


class ResetPasswordSerializer(serializers.Serializer):
    """سریالایزر برای تنظیم رمز عبور جدید"""
    
    password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        error_messages={
            'required': 'رمز عبور اجباری است',
        }
    )
    
    password_confirm = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        error_messages={
            'required': 'تکرار رمز عبور اجباری است',
        }
    )
    
    def validate_password(self, value):
        """اعتبارسنجی رمز عبور"""
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value
    
    def validate(self, attrs):
        """بررسی تطابق رمز عبور"""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': 'رمز عبور و تکرار آن باید یکسان باشند'
            })
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    """سریالایزر برای نمایش اطلاعات کاربر"""
    
    full_name = serializers.ReadOnlyField(source='get_full_name')
    profile_complete = serializers.ReadOnlyField(source='is_profile_complete')
    
    class Meta:
        model = User
        fields = [
            'id', 'phone_number', 'first_name', 'last_name', 'email',
            'address', 'full_name', 'profile_complete', 'date_joined',
            'last_login'
        ]
        read_only_fields = ['id', 'phone_number', 'date_joined', 'last_login']


class UpdateProfileSerializer(serializers.ModelSerializer):
    """سریالایزر برای ویرایش اطلاعات کاربر"""
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'address']
    
    def validate_first_name(self, value):
        """اعتبارسنجی نام"""
        if value and not value.strip():
            raise serializers.ValidationError('نام نمی‌تواند خالی باشد')
        if value and not re.match(r'^[آ-یa-zA-Z\s]+', value):

            raise serializers.ValidationError('نام فقط می‌تواند شامل حروف فارسی و انگلیسی باشد')
        return value.strip() if value else value
    
    def validate_last_name(self, value):
        """اعتبارسنجی نام خانوادگی"""
        if value and not value.strip():
            raise serializers.ValidationError('نام خانوادگی نمی‌تواند خالی باشد')
        if value and not re.match(r'^[آ-یa-zA-Z\s]+', value):
            raise serializers.ValidationError('نام خانوادگی فقط می‌تواند شامل حروف فارسی و انگلیسی باشد')
        return value.strip() if value else value
    
    def validate_email(self, value):
        """اعتبارسنجی ایمیل"""
        if value:
            # بررسی تکراری نبودن ایمیل
            if User.objects.exclude(id=self.instance.id if self.instance else None).filter(email=value).exists():
                raise serializers.ValidationError('این ایمیل قبلاً ثبت شده است')
        return value


class ChangePasswordSerializer(serializers.Serializer):
    """سریالایزر برای تغییر رمز عبور"""
    
    old_password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        error_messages={
            'required': 'رمز عبور فعلی اجباری است',
        }
    )
    
    new_password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        error_messages={
            'required': 'رمز عبور جدید اجباری است',
        }
    )
    
    new_password_confirm = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        error_messages={
            'required': 'تکرار رمز عبور جدید اجباری است',
        }
    )
    
    def validate_old_password(self, value):
        """اعتبارسنجی رمز عبور فعلی"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('رمز عبور فعلی اشتباه است')
        return value
    
    def validate_new_password(self, value):
        """اعتبارسنجی رمز عبور جدید"""
        try:
            validate_password(value, user=self.context['request'].user)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value
    
    def validate(self, attrs):
        """بررسی تطابق رمز عبور جدید"""
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({
                'new_password_confirm': 'رمز عبور جدید و تکرار آن باید یکسان باشند'
            })
        
        if attrs['old_password'] == attrs['new_password']:
            raise serializers.ValidationError({
                'new_password': 'رمز عبور جدید باید با رمز عبور فعلی متفاوت باشد'
            })
        
        return attrs


class UserProfileDetailSerializer(serializers.ModelSerializer):
    """سریالایزر جزئیات پروفایل کاربر"""
    
    user_info = UserProfileSerializer(source='user', read_only=True)
    
    class Meta:
        model = UserProfile
        fields = [
            'avatar', 'birth_date', 'gender', 'national_code',
            'city', 'postal_code', 'created_at', 'updated_at', 'user_info'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def validate_national_code(self, value):
        """اعتبارسنجی کد ملی"""
        if value:
            if len(value) != 10 or not value.isdigit():
                raise serializers.ValidationError('کد ملی باید 10 رقم باشد')
            
            # بررسی تکراری نبودن کد ملی
            if UserProfile.objects.exclude(id=self.instance.id if self.instance else None).filter(national_code=value).exists():
                raise serializers.ValidationError('این کد ملی قبلاً ثبت شده است')
        
        return value