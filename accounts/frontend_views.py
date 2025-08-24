from django.shortcuts import render
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required

def frontend_auth(request):
    """صفحه فرانت‌اند احراز هویت"""
    return render(request, 'auth/frontend.html')
def login_view(request):
    return render(request, 'auth/login.html')

def login_otp_view(request):
    return render(request, 'auth/login_otp.html')

def register_view(request):
    return render(request, 'auth/register.html')

# صفحات نیازمند لاگین
@login_required
def profile_view(request):
    return render(request, 'auth/profile.html')

@login_required
def update_profile_view(request):
    return render(request, 'auth/updateprofile.html')

@login_required
def change_password_view(request):
    return render(request, 'auth/changepassword.html')

def api_docs(request):
    """مستندات API"""
    docs_html = """
    <!DOCTYPE html>
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>مستندات API - سیستم احراز هویت</title>
        <style>
            body { 
                font-family: Tahoma, Arial, sans-serif; 
                line-height: 1.6; 
                margin: 0; 
                padding: 20px; 
                background: #f5f5f5; 
            }
            .container { 
                max-width: 1200px; 
                margin: 0 auto; 
                background: white; 
                padding: 30px; 
                border-radius: 10px; 
                box-shadow: 0 2px 10px rgba(0,0,0,0.1); 
            }
            h1, h2, h3 { color: #333; }
            h1 { text-align: center; color: #667eea; }
            .endpoint { 
                background: #f8f9fa; 
                border-right: 4px solid #667eea; 
                padding: 15px; 
                margin: 15px 0; 
                border-radius: 5px; 
            }
            .method { 
                background: #28a745; 
                color: white; 
                padding: 3px 8px; 
                border-radius: 3px; 
                font-size: 12px; 
                font-weight: bold; 
            }
            .method.post { background: #007bff; }
            .method.put { background: #ffc107; color: #212529; }
            .method.get { background: #28a745; }
            .method.delete { background: #dc3545; }
            pre { 
                background: #2d3748; 
                color: #e2e8f0; 
                padding: 15px; 
                border-radius: 5px; 
                overflow-x: auto; 
                font-size: 14px; 
            }
            .nav { 
                background: #667eea; 
                padding: 10px; 
                margin: -30px -30px 30px -30px; 
                border-radius: 10px 10px 0 0; 
            }
            .nav a { 
                color: white; 
                text-decoration: none; 
                margin: 0 15px; 
                padding: 5px 10px; 
                border-radius: 3px; 
                transition: background 0.3s; 
            }
            .nav a:hover { background: rgba(255,255,255,0.2); }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="nav">
                <a href="/">🏠 فرانت‌اند</a>
                <a href="/admin/">👑 پنل ادمین</a>
                <a href="/api/auth/">🔗 API Base</a>
                <a href="#endpoints">📋 APIها</a>
            </div>

            <h1>🔐 مستندات API سیستم احراز هویت</h1>

            <div id="endpoints">
                <h2>🔗 Base URL</h2>
                <p><code>http://127.0.0.1:8000/api/auth/</code></p>

                <h2>📱 ثبت‌نام</h2>

                <div class="endpoint">
                    <h3><span class="method post">POST</span> /send-otp/</h3>
                    <p>ارسال کد OTP برای ثبت‌نام</p>
                    <pre>{
  "phone_number": "09123456789",
  "otp_type": "register"
}</pre>
                </div>

                <div class="endpoint">
                    <h3><span class="method post">POST</span> /verify-otp/</h3>
                    <p>تایید کد OTP</p>
                    <pre>{
  "phone_number": "09123456789",
  "code": "123456",
  "otp_type": "register"
}</pre>
                </div>

                <div class="endpoint">
                    <h3><span class="method post">POST</span> /complete-profile/</h3>
                    <p>تکمیل اطلاعات پروفایل</p>
                    <pre>{
  "phone_number": "09123456789",
  "first_name": "علی",
  "last_name": "احمدی",
  "password": "SecurePass123",
  "password_confirm": "SecurePass123"
}</pre>
                </div>

                <h2>🔑 ورود</h2>

                <div class="endpoint">
                    <h3><span class="method post">POST</span> /login/</h3>
                    <p>ورود با رمز عبور</p>
                    <pre>{
  "phone_number": "09123456789",
  "password": "SecurePass123"
}</pre>
                </div>

                <div class="endpoint">
                    <h3><span class="method post">POST</span> /send-otp/ (ورود OTP)</h3>
                    <p>درخواست کد OTP برای ورود</p>
                    <pre>{
  "phone_number": "09123456789",
  "otp_type": "login"
}</pre>
                </div>

                <h2>🔄 بازیابی رمز عبور</h2>

                <div class="endpoint">
                    <h3><span class="method post">POST</span> /reset-password/</h3>
                    <p>مرحله 1: درخواست کد بازیابی</p>
                    <pre>{
  "phone_number": "09123456789"
}</pre>
                    <p>مرحله 2: تنظیم رمز جدید</p>
                    <pre>{
  "phone_number": "09123456789",
  "code": "123456",
  "password": "NewPassword123",
  "password_confirm": "NewPassword123"
}</pre>
                </div>

                <h2>👤 مدیریت پروفایل</h2>
                <p><strong>نکته:</strong> تمام درخواست‌های زیر نیاز به header احراز هویت دارند:</p>
                <pre>Authorization: Bearer {access_token}</pre>

                <div class="endpoint">
                    <h3><span class="method get">GET</span> /profile/</h3>
                    <p>مشاهده اطلاعات پروفایل</p>
                </div>

                <div class="endpoint">
                    <h3><span class="method put">PUT</span> /profile/update/</h3>
                    <p>ویرایش اطلاعات پروفایل</p>
                    <pre>{
  "first_name": "محمد",
  "last_name": "رضایی",
  "email": "mohammad@example.com",
  "address": "تهران، خیابان..."
}</pre>
                </div>

                <div class="endpoint">
                    <h3><span class="method post">POST</span> /profile/change-password/</h3>
                    <p>تغییر رمز عبور</p>
                    <pre>{
  "old_password": "OldPassword123",
  "new_password": "NewPassword123",
  "new_password_confirm": "NewPassword123"
}</pre>
                </div>

                <div class="endpoint">
                    <h3><span class="method get">GET</span> /profile/stats/</h3>
                    <p>آمار و اطلاعات کاربر</p>
                </div>

                <h2>🚪 خروج</h2>

                <div class="endpoint">
                    <h3><span class="method post">POST</span> /logout/</h3>
                    <p>خروج از سیستم</p>
                    <pre>{
  "refresh": "{refresh_token}"
}</pre>
                </div>

                <div class="endpoint">
                    <h3><span class="method post">POST</span> /token/refresh/</h3>
                    <p>تجدید access token</p>
                    <pre>{
  "refresh": "{refresh_token}"
}</pre>
                </div>

                <h2>📋 فرمت پاسخ‌ها</h2>

                <h3>✅ پاسخ موفق:</h3>
                <pre>{
  "success": true,
  "message": "عملیات با موفقیت انجام شد",
  "data": {
    // اطلاعات درخواستی
  }
}</pre>

                <h3>❌ پاسخ خطا:</h3>
                <pre>{
  "success": false,
  "message": "پیام خطا",
  "errors": {
    "field_name": ["لیست خطاها"]
  },
  "data": null
}</pre>

                <h2>🔐 کدهای وضعیت</h2>
                <ul>
                    <li><strong>200:</strong> موفقیت‌آمیز</li>
                    <li><strong>201:</strong> ایجاد موفقیت‌آمیز</li>
                    <li><strong>400:</strong> درخواست نامعتبر</li>
                    <li><strong>401:</strong> غیرمجاز (نیاز به احراز هویت)</li>
                    <li><strong>422:</strong> اطلاعات ورودی نامعتبر</li>
                    <li><strong>429:</strong> بیش از حد درخواست (Rate Limited)</li>
                    <li><strong>500:</strong> خطای سرور</li>
                </ul>

                <h2>⚡ نکات مهم</h2>
                <ul>
                    <li>کدهای OTP در terminal نمایش داده می‌شوند</li>
                    <li>مدت زمان اعتبار OTP: 5 دقیقه</li>
                    <li>محدودیت تلاش OTP: 3 بار</li>
                    <li>مدت زمان محدودیت درخواست: 2 دقیقه</li>
                    <li>مدت اعتبار Access Token: 24 ساعت</li>
                    <li>مدت اعتبار Refresh Token: 30 روز</li>
                </ul>
            </div>
        </div>
    </body>
    </html>
    """
    return HttpResponse(docs_html)