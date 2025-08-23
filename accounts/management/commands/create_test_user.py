
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.models import UserProfile

User = get_user_model()


class Command(BaseCommand):
    """کامند برای ایجاد کاربر تستی"""
    
    help = 'ایجاد کاربر تستی برای آزمایش سیستم'
    
    def add_arguments(self, parser):
        parser.add_argument('phone_number', type=str, help='شماره تلفن کاربر')
        parser.add_argument('--password', type=str, default='Test123456', help='رمز عبور')
        parser.add_argument('--first-name', type=str, default='کاربر', help='نام')
        parser.add_argument('--last-name', type=str, default='تستی', help='نام خانوادگی')
        parser.add_argument('--verified', action='store_true', help='کاربر تایید شده باشد')
        parser.add_argument('--staff', action='store_true', help='کاربر staff باشد')
        parser.add_argument('--superuser', action='store_true', help='کاربر superuser باشد')
    
    def handle(self, *args, **options):
        phone_number = options['phone_number']
        
        # بررسی وجود کاربر
        if User.objects.filter(phone_number=phone_number).exists():
            self.stdout.write(
                self.style.ERROR(f'❌ کاربری با شماره {phone_number} وجود دارد')
            )
            return
        
        # ایجاد کاربر
        user_data = {
            'phone_number': phone_number,
            'first_name': options['first_name'],
            'last_name': options['last_name'],
            'is_verified': options['verified'],
            'profile_completed': True,
            'is_staff': options['staff'],
            'is_superuser': options['superuser'],
        }
        
        user = User.objects.create_user(
            password=options['password'],
            **user_data
        )
        
        # ایجاد پروفایل
        UserProfile.objects.get_or_create(user=user)
        
        # نمایش اطلاعات
        self.stdout.write(self.style.SUCCESS('✅ کاربر تستی ایجاد شد:'))
        self.stdout.write(f'📱 شماره تلفن: {phone_number}')
        self.stdout.write(f'👤 نام: {user.get_full_name()}')
        self.stdout.write(f'🔑 رمز عبور: {options["password"]}')
        self.stdout.write(f'✅ تایید شده: {"بله" if user.is_verified else "خیر"}')
        self.stdout.write(f'⚡ Staff: {"بله" if user.is_staff else "خیر"}')
        self.stdout.write(f'🔴 Superuser: {"بله" if user.is_superuser else "خیر"}')

