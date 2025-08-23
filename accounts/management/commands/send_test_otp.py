
from django.core.management.base import BaseCommand
from accounts.services import OTPService


class Command(BaseCommand):
    """کامند برای ارسال OTP تستی"""
    
    help = 'ارسال کد OTP تستی به شماره مشخص'
    
    def add_arguments(self, parser):
        parser.add_argument('phone_number', type=str, help='شماره تلفن')
        parser.add_argument(
            '--type',
            type=str,
            choices=['register', 'login', 'password_reset'],
            default='register',
            help='نوع OTP'
        )
    
    def handle(self, *args, **options):
        phone_number = options['phone_number']
        otp_type = options['type']
        
        try:
            otp = OTPService.generate_otp(phone_number, otp_type)
            
            self.stdout.write(self.style.SUCCESS('✅ کد OTP تستی ایجاد شد:'))
            self.stdout.write(f'📱 شماره: {phone_number}')
            self.stdout.write(f'🔢 کد: {otp.code}')
            self.stdout.write(f'📋 نوع: {otp.get_otp_type_display()}')
            self.stdout.write(f'⏰ انقضا: {otp.expires_at}')
            self.stdout.write(f'⏱️ زمان باقی‌مانده: {otp.remaining_time} ثانیه')
            
        except ValueError as e:
            self.stdout.write(self.style.ERROR(f'❌ خطا: {e}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ خطای غیرمنتظره: {e}'))


"""
🔧 راهنمای استفاده از کامندها:

1️⃣ پاک کردن OTPهای منقضی:
python manage.py cleanup_expired_otps
python manage.py cleanup_expired_otps --days=3 --dry-run

2️⃣ پاک کردن تلاش‌های ورود قدیمی:
python manage.py cleanup_old_login_attempts
python manage.py cleanup_old_login_attempts --days=7 --keep-failed

3️⃣ مشاهده آمار سیستم:
python manage.py user_stats

4️⃣ ایجاد کاربر تستی:
python manage.py create_test_user 09123456789
python manage.py create_test_user 09123456789 --verified --staff
python manage.py create_test_user 09123456789 --superuser --first-name=ادمین --last-name=سیستم

5️⃣ ارسال OTP تستی:
python manage.py send_test_otp 09123456789
python manage.py send_test_otp 09123456789 --type=login

💡 نکات:
- این کامندها را می‌توان در cron job قرار داد
- برای محیط production حتماً از --dry-run استفاده کنید
- کامندهای cleanup را روزانه اجرا کنید
"""