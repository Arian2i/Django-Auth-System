# Django OTP Authentication System

A comprehensive Django-based authentication system with One-Time Password (OTP) verification via SMS and email. This system provides secure user registration, login, password reset, and profile management features.

---

## Features

- **User Registration** with email and phone verification
- **OTP Authentication** via SMS and Email
- **Login/Logout** functionality
- **Password Reset** with OTP verification
- **Profile Management**
- **JWT Token** authentication
- **Rate Limiting** for security
- **Mobile-responsive** templates

---

## Prerequisites

Before you begin, ensure you have the following installed on your Ubuntu system:

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python 3 and pip
sudo apt install python3 python3-pip python3-venv -y

# Install PostgreSQL (optional)
sudo apt install postgresql postgresql-contrib -y
Installation
1. Clone the Repository
bash
Copy code
git clone git@github.com:Arian2i/Django-Auth-System.git
cd Django-Auth-System
2. Create Virtual Environment
bash
Copy code
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
3. Install Dependencies
bash
Copy code
pip install -r requirements.txt
4. Environment Configuration
Create a .env file in the project root:

bash
Copy code
cp .env.example .env
Edit .env and configure the variables:

env
Copy code
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (SQLite for development)
DATABASE_URL=sqlite:///db.sqlite3

# Or PostgreSQL for production
# DATABASE_URL=postgresql://username:password@localhost:5432/dbname

# Email Configuration (Gmail SMTP)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# SMS Configuration (Kavenegar SMS Service)
KAVENEGAR_API_KEY=your-kavenegar-api-key
KAVENEGAR_SENDER=your-sender-number

# JWT Settings
JWT_SECRET_KEY=your-jwt-secret-key
JWT_EXPIRATION_HOURS=24

# Redis (for caching and rate limiting)
REDIS_URL=redis://localhost:6379/0
5. Database Setup
bash
Copy code
python manage.py makemigrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
6. Install Redis (for caching and rate limiting)
bash
Copy code
sudo apt install redis-server -y
sudo systemctl start redis-server
sudo systemctl enable redis-server
sudo systemctl status redis-server
Usage
Run Development Server
bash
Copy code
source venv/bin/activate
python manage.py runserver
Access the app at: http://127.0.0.1:8000/

Authentication Endpoints
Method	URL	Description	Fields
POST	/auth/register/	Register a new user	email, phone_number, password, first_name, last_name
POST	/auth/verify-otp/	Verify OTP	email or phone_number, otp, verification_type
POST	/auth/login/	Login	username (email or phone), password
POST	/auth/reset-password/	Request password reset	email or phone_number
POST	/auth/change-password/	Change password	old_password, new_password

API Examples
Register a new user
json
Copy code
POST /auth/register/
{
  "email": "user@example.com",
  "phone_number": "+989123456789",
  "password": "securepassword123",
  "first_name": "John",
  "last_name": "Doe"
}
Verify OTP
json
Copy code
POST /auth/verify-otp/
{
  "email": "user@example.com",
  "otp": "123456",
  "verification_type": "email"
}
Login
json
Copy code
POST /auth/login/
{
  "username": "user@example.com",
  "password": "securepassword123"
}
Configuration
SMS Configuration (Kavenegar)
Sign up at Kavenegar

Get API key and sender number

Add to .env:

env
Copy code
KAVENEGAR_API_KEY=your-api-key
KAVENEGAR_SENDER=your-sender-number
Email Configuration (Gmail)
Enable 2FA for Gmail account

Generate an app password

Add to .env:

env
Copy code
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
Database Configuration
SQLite (Development)
env
Copy code
DATABASE_URL=sqlite:///db.sqlite3
PostgreSQL (Production)
bash
Copy code
sudo apt install libpq-dev -y
sudo -u postgres psql
CREATE DATABASE your_db_name;
CREATE USER your_username WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE your_db_name TO your_username;
\q
env
Copy code
DATABASE_URL=postgresql://your_username:your_password@localhost:5432/your_db_name
Security Features
Rate Limiting to prevent brute force attacks

OTP Expiration (5 minutes)

Password Hashing with Django built-in

JWT Tokens for authentication

CSRF Protection

Input Validation & Sanitization

Testing
bash
Copy code
python manage.py test auth_app

# Run tests with coverage
pip install coverage
coverage run --source='.' manage.py test auth_app
coverage report
coverage html
Deployment (Gunicorn + Nginx)
Install Gunicorn:

bash
Copy code
pip install gunicorn
Create systemd service:

ini
Copy code
sudo nano /etc/systemd/system/django-otp.service
ini
Copy code
[Unit]
Description=Django OTP Auth
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/your/project
Environment="PATH=/path/to/your/project/venv/bin"
ExecStart=/path/to/your/project/venv/bin/gunicorn --workers 3 --bind unix:/path/to/your/project/django-otp.sock your_project.wsgi:application

[Install]
WantedBy=multi-user.target
Start & enable service:

bash
Copy code
sudo systemctl start django-otp
sudo systemctl enable django-otp
Configure Nginx:

bash
Copy code
sudo nano /etc/nginx/sites-available/django-otp
sudo ln -s /etc/nginx/sites-available/django-otp /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
Troubleshooting
Redis Connection Error

bash
Copy code
sudo systemctl status redis-server
sudo systemctl restart redis-server
Database Migration Issues

bash
Copy code
python manage.py migrate auth_app zero
python manage.py migrate auth_app
Email or SMS not sending: check .env credentials, API keys, and number formats.

Contributing
Fork the repository

Create a feature branch: git checkout -b feature/new-feature

Commit your changes: git commit -am 'Add new feature'

Push to branch: git push origin feature/new-feature

Submit a pull request

License
This project is licensed under the MIT License - see the LICENSE file for details.

Changelog
Version 1.0.0
Initial release

User registration and verification

OTP authentication via SMS and email

JWT token authentication

Password reset functionality

Rate limiting and security features
