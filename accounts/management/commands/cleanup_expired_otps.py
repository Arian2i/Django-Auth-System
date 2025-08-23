from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import OTPCode


class Command(BaseCommand):
    """کامند برای پاک کردن کدهای OTP منقضی شده"""
    
    help = 'حذف کدهای OTP منقضی شده و استفاده شده'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=7,
            help='حذف کدهای قدیمی‌تر از چند روز (پیش‌فرض: 7)'
        )
        
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='نمایش کدهایی که حذف خواهند شد بدون حذف واقعی'
        )
    
    def handle(self, *args, **options):
        days = options['days']
        dry_run = options['dry_run']
        
        # تاریخ مبنا برای حذف
        cutoff_date = timezone.now() - timezone.timedelta(days=days)
        
        # کدهای منقضی شده یا استفاده شده
        expired_otps = OTPCode.objects.filter(
            created_at__lt=cutoff_date
        ).filter(
            models.Q(expires_at__lt=timezone.now()) | 
            models.Q(is_used=True)
        )
        
        count = expired_otps.count()
        
        if dry_run:
            self.stdout.write(
                self.style.WARNING(f'🔍 تست: {count} کد OTP برای حذف یافت شد')
            )
            
            for otp in expired_otps[:10]:  # نمایش 10 مورد اول
                status = "منقضی" if otp.is_expired() else "استفاده شده"
                self.stdout.write(f'  - {otp.phone_number}: {otp.code} ({status})')
                
            if count > 10:
                self.stdout.write(f'  ... و {count - 10} مورد دیگر')
        else:
            deleted_count = expired_otps.delete()[0]
            
            self.stdout.write(
                self.style.SUCCESS(f'✅ {deleted_count} کد OTP منقضی حذف شدند')
            )
            
            if deleted_count > 0:
                self.stdout.write('📊 آمار حذف شده:')
                self.stdout.write(f'  - کدهای قدیمی‌تر از {days} روز')
                self.stdout.write(f'  - کدهای منقضی شده یا استفاده شده')

