# Django OTP Authentication System

A comprehensive Django-based authentication system with One-Time Password (OTP) verification via SMS. This system provides secure user registration, login, password reset, and profile management features.

## Features

- **User Registration** with email and phone verification
- **OTP Authentication** via SMS and 
- **Login/Logout** functionality
- **Password Reset** with OTP verification
- **Profile Management** 
- **JWT Token** authentication
- **Rate Limiting** for security
- **Mobile-responsive** templates

## Prerequisites

Before you begin, ensure you have the following installed on your Ubuntu system:

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python 3 and pip
sudo apt install python3 python3-pip python3-venv -y

# Install PostgreSQL (optional, you can use SQLite for development)
sudo apt install postgresql postgresql-contrib -y
```

## Installation

### 1. Clone the Repository

```bash
git clone git@github.com:Arian2i/Django-Auth-System.git

cd django-otp-auth
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

### 3. Install Dependencies

```bash
# Install required packages
pip install -r REQ.txt
```

### 4. Environment Configuration

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

### 5. Database Setup

```bash
# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

### 6. Install Redis (for caching and rate limiting)

```bash
# Install Redis
sudo apt install redis-server -y

# Start Redis service
sudo systemctl start redis-server
sudo systemctl enable redis-server

# Check Redis status
sudo systemctl status redis-server
```

## Usage

### 1. Run Development Server

```bash
# Activate virtual environment
source venv/bin/activate

# Run the development server
python manage.py runserver
```



## Configuration

### SMS Configuration (Kavenegar)

1. Sign up at [Kavenegar](https://kavenegar.com)
2. Get your API key from the dashboard
3. Add the API key to your `.env` file:

```bash
KAVENEGAR_API_KEY=your-api-key-here
KAVENEGAR_SENDER=your-sender-number
```



## Security Features

- **Rate Limiting**: Prevents brute force attacks
- **OTP Expiration**: OTP codes expire after 5 minutes
- **Password Hashing**: Uses Django's built-in password hashing
- **JWT Tokens**: Secure token-based authentication
- **CSRF Protection**: Built-in CSRF protection for forms
- **Input Validation**: Comprehensive input validation and sanitization

## Support

If you encounter any issues or have questions, please:

1. Check the troubleshooting section above
2. Search existing issues on GitHub
3. Create a new issue with detailed information about your problem

## Changelog

### Version 1.0.0
- Initial release
- User registration and verification
- OTP authentication via SMS and email
- JWT token authentication
- Password reset functionality
- Rate limiting and security features
