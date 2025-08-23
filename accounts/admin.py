# accounts/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import ReadOnlyPasswordHashField
from django.core.exceptions import ValidationError
from django import forms
from .models import User, OTPCode, LoginAttempt, UserProfile


class UserCreationForm(forms.ModelForm):
    """فرم ایجاد کاربر جدید"""
    
    password1 = forms.CharField(
        label='رمز عبور',
        widget=forms.PasswordInput,
        help_text='رمز عبور باید حداقل 8 کاراکتر باشد'
    )
    password2 = forms.CharField(
        label='تکرار رمز عبور',
        widget=forms.PasswordInput,
        help_text='رمز عبور را مجدداً وارد کنید'
    )
    
    class Meta:
        model = User
        fields = ('phone_number', 'first_name', 'last_name', 'email')
    
    def clean_password2(self):
        """بررسی تطابق رمز عبورها"""
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise ValidationError("رمز عبورها با هم مطابقت ندارند")
        return password2
    
    def save(self, commit=True):
        """ذخیره کاربر با رمز عبور رمزنگاری شده"""
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


class UserChangeForm(forms.ModelForm):
    """فرم تغییر اطلاعات کاربر"""
    
    password = ReadOnlyPasswordHashField(
        label="رمز عبور",
        help_text='برای تغییر رمز عبور، <a href="../password/">اینجا کلیک کنید</a>.'
    )
    
    class Meta:
        model = User
        fields = (
            'phone_number', 'first_name', 'last_name', 'email', 'address',
            'password', 'is_active', 'is_staff', 'is_superuser', 'is_verified',
            'profile_completed', 'groups', 'user_permissions'
        )


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """پنل ادمین کاربران"""
    
    form = UserChangeForm
    add_form = UserCreationForm
    
    list_display = (
        'phone_number', 'get_full_name', 'email', 'is_verified', 
        'profile_completed', 'is_active', 'is_staff', 'date_joined'
    )
    
    list_filter = (
        'is_staff', 'is_superuser', 'is_active', 'is_verified', 
        'profile_completed', 'date_joined'
    )
    
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('phone_number', 'password')
        }),
        ('اطلاعات شخصی', {
            'fields': ('first_name', 'last_name', 'email', 'address')
        }),
        ('دسترسی‌ها', {
            'fields': (
                'is_active', 'is_staff', 'is_superuser', 'is_verified', 
                'profile_completed', 'groups', 'user_permissions'
            )
        }),
        ('تاریخ‌ها', {
            'fields': ('last_login', 'date_joined')
        }),
    )
    
    add_fieldsets = (
        ('ایجاد کاربر جدید', {
            'classes': ('wide',),
            'fields': (
                'phone_number', 'first_name', 'last_name', 'email',
                'password1', 'password2', 'is_active', 'is_staff'
            )
        }),
    )
    
    search_fields = ('phone_number', 'first_name', 'last_name', 'email')
    ordering = ('-date_joined',)
    filter_horizontal = ('groups', 'user_permissions')
    
    readonly_fields = ('date_joined', 'last_login')
    
    def get_full_name(self, obj):
        """نام کامل کاربر"""
        return obj.get_full_name()
    get_full_name.short_description = 'نام کامل'
    
    actions = ['make_verified', 'make_unverified', 'activate_users', 'deactivate_users']
    
    def make_verified(self, request, queryset):
        """تایید کردن کاربران انتخابی"""
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} کاربر تایید شدند.')
    make_verified.short_description = 'تایید کاربران انتخابی'
    
    def make_unverified(self, request, queryset):
        """لغو تایید کاربران انتخابی"""
        updated = queryset.update(is_verified=False)
        self.message_user(request, f'{updated} کاربر لغو تایید شدند.')
    make_unverified.short_description = 'لغو تایید کاربران انتخابی'
    
    def activate_users(self, request, queryset):
        """فعال کردن کاربران انتخابی"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} کاربر فعال شدند.')
    activate_users.short_description = 'فعال کردن کاربران انتخابی'
    
    def deactivate_users(self, request, queryset):
        """غیرفعال کردن کاربران انتخابی"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} کاربر غیرفعال شدند.')
    deactivate_users.short_description = 'غیرفعال کردن کاربران انتخابی'


@admin.register(OTPCode)
class OTPCodeAdmin(admin.ModelAdmin):
    """پنل ادمین کدهای تایید"""
    
    list_display = (
        'phone_number', 'code', 'otp_type', 'is_used', 'attempts',
        'created_at', 'expires_at', 'is_expired_status'
    )
    
    list_filter = (
        'otp_type', 'is_used', 'created_at', 'expires_at'
    )
    
    search_fields = ('phone_number', 'code')
    
    readonly_fields = ('created_at', 'expires_at', 'is_expired_status', 'remaining_time_display')
    
    ordering = ('-created_at',)
    
    fieldsets = (
        ('اطلاعات کد', {
            'fields': ('phone_number', 'code', 'otp_type')
        }),
        ('وضعیت', {
            'fields': ('is_used', 'attempts')
        }),
        ('زمان‌بندی', {
            'fields': ('created_at', 'expires_at', 'is_expired_status', 'remaining_time_display')
        }),
    )
    
    def is_expired_status(self, obj):
        """وضعیت انقضای کد"""
        if obj.is_expired():
            return '❌ منقضی شده'
        return '✅ معتبر'
    is_expired_status.short_description = 'وضعیت انقضا'
    
    def remaining_time_display(self, obj):
        """زمان باقی‌مانده تا انقضا"""
        remaining = obj.remaining_time
        if remaining > 0:
            minutes = remaining // 60
            seconds = remaining % 60
            return f'{minutes}:{seconds:02d} دقیقه'
        return 'منقضی شده'
    remaining_time_display.short_description = 'زمان باقی‌مانده'
    
    actions = ['mark_as_used', 'mark_as_unused']
    
    def mark_as_used(self, request, queryset):
        """علامت‌گذاری کدها به عنوان استفاده شده"""
        updated = queryset.update(is_used=True)
        self.message_user(request, f'{updated} کد به عنوان استفاده شده علامت‌گذاری شدند.')
    mark_as_used.short_description = 'علامت‌گذاری به عنوان استفاده شده'
    
    def mark_as_unused(self, request, queryset):
        """علامت‌گذاری کدها به عنوان استفاده نشده"""
        updated = queryset.update(is_used=False)
        self.message_user(request, f'{updated} کد به عنوان استفاده نشده علامت‌گذاری شدند.')
    mark_as_unused.short_description = 'علامت‌گذاری به عنوان استفاده نشده'


@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    """پنل ادمین تلاش‌های ورود"""
    
    list_display = (
        'phone_number', 'success_status', 'ip_address', 'attempt_time', 'failure_reason'
    )
    
    list_filter = (
        'success', 'attempt_time', 'failure_reason'
    )
    
    search_fields = ('phone_number', 'ip_address', 'failure_reason')
    
    readonly_fields = ('attempt_time',)
    
    ordering = ('-attempt_time',)
    
    fieldsets = (
        ('اطلاعات تلاش', {
            'fields': ('phone_number', 'success', 'failure_reason')
        }),
        ('اطلاعات فنی', {
            'fields': ('ip_address', 'user_agent', 'attempt_time')
        }),
    )
    
    def success_status(self, obj):
        """وضعیت موفقیت تلاش"""
        if obj.success:
            return '✅ موفق'
        return '❌ ناموفق'
    success_status.short_description = 'وضعیت'
    
    actions = ['delete_old_attempts']
    
    def delete_old_attempts(self, request, queryset):
        """حذف تلاش‌های قدیمی"""
        from django.utils import timezone
        from datetime import timedelta
        
        old_date = timezone.now() - timedelta(days=30)
        deleted_count = LoginAttempt.objects.filter(attempt_time__lt=old_date).count()
        LoginAttempt.objects.filter(attempt_time__lt=old_date).delete()
        
        self.message_user(request, f'{deleted_count} تلاش قدیمی حذف شدند.')
    delete_old_attempts.short_description = 'حذف تلاش‌های قدیمی (بیش از 30 روز)'


class UserProfileInline(admin.StackedInline):
    """پروفایل کاربر به صورت inline"""
    model = UserProfile
    can_delete = False
    verbose_name = 'پروفایل کاربر'
    verbose_name_plural = 'پروفایل کاربران'
    
    fieldsets = (
        ('اطلاعات شخصی', {
            'fields': ('avatar', 'birth_date', 'gender', 'national_code')
        }),
        ('آدرس', {
            'fields': ('city', 'postal_code')
        }),
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """پنل ادمین پروفایل کاربران"""
    
    list_display = (
        'user', 'gender', 'city', 'national_code', 'created_at', 'updated_at'
    )
    
    list_filter = (
        'gender', 'city', 'created_at', 'updated_at'
    )
    
    search_fields = ('user__phone_number', 'user__first_name', 'user__last_name', 'national_code', 'city')
    
    readonly_fields = ('created_at', 'updated_at')
    
    ordering = ('-created_at',)
    
    fieldsets = (
        ('کاربر', {
            'fields': ('user',)
        }),
        ('اطلاعات شخصی', {
            'fields': ('avatar', 'birth_date', 'gender', 'national_code')
        }),
        ('آدرس', {
            'fields': ('city', 'postal_code')
        }),
        ('زمان‌ها', {
            'fields': ('created_at', 'updated_at')
        }),
    )


# تنظیمات پنل ادمین
admin.site.site_header = 'پنل مدیریت سیستم احراز هویت'
admin.site.site_title = 'مدیریت کاربران'
admin.site.index_title = 'خوش آمدید به پنل مدیریت'

# اضافه کردن UserProfile به UserAdmin به صورت inline
UserAdmin.inlines = (UserProfileInline,)