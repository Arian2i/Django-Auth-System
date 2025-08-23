from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from accounts.models import User, OTPCode, LoginAttempt


class Command(BaseCommand):
    """کامند برای نمایش آمار کاربران"""
    
    help = 'نمایش آمار کلی سیستم کاربران'
    
    def handle(self, *args, **options):
        # آمار کاربران
        total_users = User.objects.count()
        verified_users = User.objects.filter(is_verified=True).count()
        active_users = User.objects.filter(is_active=True).count()
        completed_profiles = User.objects.filter(profile_completed=True).count()
        
        # آمار 24 ساعت گذشته
        last_24h = timezone.now() - timedelta(hours=24)
        new_users_24h = User.objects.filter(date_joined__gte=last_24h).count()
        logins_24h = LoginAttempt.objects.filter(
            attempt_time__gte=last_24h,
            success=True
        ).count()
        
        # آمار OTP
        active_otps = OTPCode.objects.filter(
            is_used=False,
            expires_at__gt=timezone.now()
        ).count()
        
        expired_otps = OTPCode.objects.filter(
            expires_at__lt=timezone.now()
        ).count()
        
        # نمایش آمار
        self.stdout.write(self.style.SUCCESS('📊 آمار سیستم کاربران'))
        self.stdout.write('=' * 50)
        
        self.stdout.write(f'👥 کل کاربران: {total_users:,}')
        self.stdout.write(f'✅ کاربران تایید شده: {verified_users:,}')
        self.stdout.write(f'🟢 کاربران فعال: {active_users:,}')
        self.stdout.write(f'📝 پروفایل‌های تکمیل: {completed_profiles:,}')
        
        self.stdout.write('\n📅 آمار 24 ساعت گذشته:')
        self.stdout.write(f'🆕 کاربران جدید: {new_users_24h:,}')
        self.stdout.write(f'🔑 ورودهای موفق: {logins_24h:,}')
        
        self.stdout.write('\n🔢 آمار OTP:')
        self.stdout.write(f'⏳ کدهای فعال: {active_otps:,}')
        self.stdout.write(f'❌ کدهای منقضی: {expired_otps:,}')
        
        # درصدها
        if total_users > 0:
            verification_rate = (verified_users / total_users) * 100
            completion_rate = (completed_profiles / total_users) * 100
            
            self.stdout.write('\n📈 نرخ‌ها:')
            self.stdout.write(f'📞 نرخ تایید شماره: {verification_rate:.1f}%')
            self.stdout.write(f'✏️ نرخ تکمیل پروفایل: {completion_rate:.1f}%')
