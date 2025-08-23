from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import LoginAttempt


class Command(BaseCommand):
    """کامند برای پاک کردن تلاش‌های ورود قدیمی"""
    
    help = 'حذف تلاش‌های ورود قدیمی'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='حذف تلاش‌های قدیمی‌تر از چند روز (پیش‌فرض: 30)'
        )
        
        parser.add_argument(
            '--keep-failed',
            action='store_true',
            help='نگه داشتن تلاش‌های ناموفق برای تجزیه و تحلیل امنیتی'
        )
    
    def handle(self, *args, **options):
        days = options['days']
        keep_failed = options['keep_failed']
        
        # تاریخ مبنا برای حذف
        cutoff_date = timezone.now() - timezone.timedelta(days=days)
        
        # تلاش‌های قدیمی
        old_attempts = LoginAttempt.objects.filter(attempt_time__lt=cutoff_date)
        
        if keep_failed:
            # فقط تلاش‌های موفق قدیمی حذف شوند
            old_attempts = old_attempts.filter(success=True)
            
        count = old_attempts.count()
        deleted_count = old_attempts.delete()[0]
        
        self.stdout.write(
            self.style.SUCCESS(f'✅ {deleted_count} تلاش ورود قدیمی حذف شدند')
        )
        
        if keep_failed:
            failed_count = LoginAttempt.objects.filter(
                attempt_time__lt=cutoff_date,
                success=False
            ).count()
            self.stdout.write(f'📊 {failed_count} تلاش ناموفق برای تجزیه و تحلیل نگه داشته شدند')
