# accounts/middleware.py

from django.http import JsonResponse
from django.core.cache import cache
from django.utils.deprecation import MiddlewareMixin
from .services import SecurityService
import json


class RateLimitMiddleware(MiddlewareMixin):
    """میدل‌ور محدودسازی نرخ درخواست"""
    
    # مسیرهایی که نیاز به محدودسازی دارند
    RATE_LIMITED_PATHS = [
        '/api/auth/send-otp/',
        '/api/auth/verify-otp/',
        '/api/auth/login/',
        '/api/auth/reset-password/',
    ]
    
    def process_request(self, request):
        """بررسی محدودیت نرخ درخواست"""
        
        # فقط برای مسیرهای مشخص شده
        if not any(request.path.startswith(path) for path in self.RATE_LIMITED_PATHS):
            return None
        
        # دریافت اطلاعات کلاینت
        ip_address = SecurityService.get_client_ip(request)
        user_agent = SecurityService.get_user_agent(request)
        
        # کلید منحصر به فرد برای هر کلاینت
        cache_key = f"rate_limit_{ip_address}_{hash(user_agent)}"
        
        # تنظیمات محدودیت (10 درخواست در 5 دقیقه)
        limit = 10
        window = 300  # 5 minutes
        
        # دریافت تعداد درخواست‌های فعلی
        current_requests = cache.get(cache_key, 0)
        
        # بررسی محدودیت
        if current_requests >= limit:
            return JsonResponse({
                'success': False,
                'message': 'تعداد درخواست‌های شما بیش از حد مجاز است. لطفاً 5 دقیقه صبر کنید',
                'error_code': 'RATE_LIMIT_EXCEEDED',
                'data': {
                    'limit': limit,
                    'window': window,
                    'retry_after': cache.ttl(cache_key) or window
                }
            }, status=429)
        
        # افزایش شمارنده
        cache.set(cache_key, current_requests + 1, window)
        
        return None


class SecurityHeadersMiddleware(MiddlewareMixin):
    """میدل‌ور اضافه کردن هدرهای امنیتی"""
    
    def process_response(self, request, response):
        """اضافه کردن هدرهای امنیتی"""
        
        # هدرهای امنیتی
        security_headers = {
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'X-XSS-Protection': '1; mode=block',
            'Referrer-Policy': 'strict-origin-when-cross-origin',
            'Content-Security-Policy': "default-src 'self'",
        }
        
        for header, value in security_headers.items():
            response[header] = value
        
        return response


class RequestLoggingMiddleware(MiddlewareMixin):
    """میدل‌ور لاگ کردن درخواست‌ها"""
    
    def process_request(self, request):
        """لاگ کردن درخواست‌های ورودی"""
        
        # فقط برای APIهای احراز هویت
        if request.path.startswith('/api/auth/'):
            ip_address = SecurityService.get_client_ip(request)
            user_agent = SecurityService.get_user_agent(request)
            
            print(f"\n🔍 درخواست جدید:")
            print(f"📍 مسیر: {request.method} {request.path}")
            print(f"🌐 IP: {ip_address}")
            print(f"🔧 User Agent: {user_agent[:100]}...")
            
            # لاگ کردن داده‌های POST (بدون رمز عبور)
            if request.method == 'POST':
                try:
                    data = json.loads(request.body) if request.body else {}
                    # حذف فیلدهای حساس
                    sensitive_fields = ['password', 'old_password', 'new_password', 'password_confirm']
                    for field in sensitive_fields:
                        if field in data:
                            data[field] = '***'
                    print(f"📋 داده‌ها: {data}")
                except:
                    pass
            
        return None
    
    def process_response(self, request, response):
        """لاگ کردن پاسخ‌ها"""
        
        if request.path.startswith('/api/auth/'):
            print(f"✅ پاسخ: {response.status_code}")
            print("-" * 50)
            
        return response


class CORSMiddleware(MiddlewareMixin):
    """میدل‌ور CORS سفارشی"""
    
    def process_response(self, request, response):
        """اضافه کردن هدرهای CORS"""
        
        # هدرهای CORS
        response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Requested-With'
        response['Access-Control-Max-Age'] = '86400'
        
        return response
    
    def process_request(self, request):
        """مدیریت درخواست‌های OPTIONS"""
        
        if request.method == 'OPTIONS':
            from django.http import HttpResponse
            response = HttpResponse()
            response['Access-Control-Allow-Origin'] = '*'
            response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
            response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Requested-With'
            response['Access-Control-Max-Age'] = '86400'
            return response
        
        return None