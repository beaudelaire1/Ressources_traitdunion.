# Authentication Module

Production-ready Django authentication module with advanced features including OAuth2 social authentication, role-based access control (RBAC), and two-factor authentication.

## Features

### Core Authentication
- ✅ Custom User model with email as username
- ✅ User registration with email verification
- ✅ Login/Logout with "remember me" functionality
- ✅ Password reset with secure tokens
- ✅ Email verification system

### Social Authentication (OAuth2)
- ✅ Google OAuth2 integration
- ✅ Facebook OAuth2 integration
- ✅ LinkedIn OAuth2 integration
- ✅ Account linking (connect social accounts to existing users)
- ✅ Token refresh support

### Permissions & RBAC
- ✅ Custom permission classes for Django views
- ✅ Custom permission classes for Django REST Framework
- ✅ Role-based access control with hierarchical roles
- ✅ Scope-based permissions (e.g., project-specific roles)
- ✅ Permission decorators for function-based views

### Two-Factor Authentication
- ✅ TOTP (Time-based One-Time Password) support
- ✅ QR code generation for authenticator apps
- ✅ SMS verification via Twilio
- ✅ Backup codes for account recovery
- ✅ Multiple device support

## Installation

### 1. Install Dependencies

```bash
pip install django>=4.2
pip install djangorestframework  # Optional, for DRF permissions
pip install pyotp qrcode[pil]    # For TOTP 2FA
pip install twilio               # For SMS 2FA
pip install requests             # For OAuth2
```

### 2. Configure Django Settings

```python
# settings.py

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Your apps
    'auth',
    'auth.social_auth',
    'auth.permissions',
    'auth.two_factor',
]

# Use custom User model
AUTH_USER_MODEL = 'auth.User'

# Email configuration
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
DEFAULT_FROM_EMAIL = 'noreply@yourapp.com'

# OAuth2 Configuration
GOOGLE_OAUTH2_CLIENT_ID = 'your-google-client-id'
GOOGLE_OAUTH2_CLIENT_SECRET = 'your-google-client-secret'

FACEBOOK_OAUTH2_CLIENT_ID = 'your-facebook-app-id'
FACEBOOK_OAUTH2_CLIENT_SECRET = 'your-facebook-app-secret'

LINKEDIN_OAUTH2_CLIENT_ID = 'your-linkedin-client-id'
LINKEDIN_OAUTH2_CLIENT_SECRET = 'your-linkedin-client-secret'

# Twilio Configuration (for SMS 2FA)
TWILIO_ACCOUNT_SID = 'your-twilio-account-sid'
TWILIO_AUTH_TOKEN = 'your-twilio-auth-token'
TWILIO_PHONE_NUMBER = '+1234567890'  # Your Twilio phone number
SMS_APP_NAME = 'Your App Name'

# TOTP Configuration
TOTP_ISSUER_NAME = 'Your App Name'

# Session configuration
SESSION_COOKIE_AGE = 1209600  # 2 weeks
SESSION_COOKIE_SECURE = True  # In production with HTTPS
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
```

### 3. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Default Roles (Optional)

```python
from auth.permissions.roles import create_default_roles

create_default_roles()
```

## Usage

### Basic Authentication Views

```python
# urls.py
from django.urls import path
from auth import views as auth_views

app_name = 'auth'

urlpatterns = [
    # Registration & Login
    path('register/', auth_views.RegisterView.as_view(), name='register'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.logout_view, name='logout'),
    
    # Email Verification
    path('verify-email/<str:token>/', auth_views.VerifyEmailView.as_view(), name='verify_email'),
    
    # Password Reset
    path('password-reset/', auth_views.PasswordResetRequestView.as_view(), name='password_reset_request'),
    path('password-reset/<str:token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    
    # Profile
    path('profile/', auth_views.ProfileView.as_view(), name='profile'),
    path('profile/edit/', auth_views.ProfileEditView.as_view(), name='profile_edit'),
]
```

### Social Authentication

```python
# urls.py
from auth.social_auth import providers

urlpatterns += [
    path('login/<str:provider>/', providers.SocialLoginView.as_view(), name='social_login'),
    path('callback/<str:provider>/', providers.SocialCallbackView.as_view(), name='social_callback'),
    path('disconnect/<str:provider>/', providers.SocialDisconnectView.as_view(), name='social_disconnect'),
]

# In your template
<a href="{% url 'auth:social_login' provider='google' %}">Login with Google</a>
<a href="{% url 'auth:social_login' provider='facebook' %}">Login with Facebook</a>
<a href="{% url 'auth:social_login' provider='linkedin' %}">Login with LinkedIn</a>
```

### Role-Based Access Control

```python
# Create roles
from auth.permissions.roles import create_role, assign_role

# Create custom role
admin_role = create_role(
    name='admin',
    display_name='Administrator',
    description='Full system access',
    permissions=['users.manage', 'content.manage', 'settings.manage']
)

# Assign role to user
assign_role(user, 'admin')

# Check user permissions
from auth.permissions.roles import has_role, has_permission

if has_role(user, 'admin'):
    print("User is an admin")

if has_permission(user, 'users.manage'):
    print("User can manage users")
```

### Django Views with Permissions

```python
from django.views import View
from auth.permissions.permissions import HasRoleMixin, IsVerifiedUser

# Class-based view requiring verified email
class VerifiedOnlyView(IsVerifiedUser, View):
    def get(self, request):
        return HttpResponse("Verified users only")

# Class-based view requiring specific role
class AdminView(HasRoleMixin, View):
    required_roles = ['admin', 'superuser']
    
    def get(self, request):
        return HttpResponse("Admin users only")

# Function-based view with decorator
from auth.permissions.permissions import require_role, require_verified_email

@require_verified_email
def verified_view(request):
    return HttpResponse("Verified users only")

@require_role('admin', 'moderator')
def admin_view(request):
    return HttpResponse("Admin or moderator only")
```

### Django REST Framework Permissions

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from auth.permissions.permissions import (
    IsVerifiedUserPermission,
    HasRolePermission,
    IsOwnerPermission,
)

# API view requiring verified email
class VerifiedAPIView(APIView):
    permission_classes = [IsVerifiedUserPermission]
    
    def get(self, request):
        return Response({'message': 'Verified users only'})

# API view requiring specific role
class AdminAPIView(APIView):
    permission_classes = [HasRolePermission]
    required_roles = ['admin']
    
    def get(self, request):
        return Response({'message': 'Admin users only'})

# API view requiring object ownership
class MyModelAPIView(APIView):
    permission_classes = [IsOwnerPermission]
    
    def get(self, request):
        return Response({'message': 'Owner access only'})
```

### TOTP Two-Factor Authentication

```python
from auth.two_factor import totp

# Enable TOTP for user
device, provisioning_uri = totp.create_totp_device(user, device_name='My Phone')

# Generate QR code
qr_code_data_uri = totp.generate_qr_code(provisioning_uri)

# In your template: <img src="{{ qr_code_data_uri }}" />

# Verify and confirm device
if totp.confirm_totp_device(device, user_entered_code):
    print("TOTP enabled successfully")

# Verify TOTP token during login
if totp.verify_totp_for_user(user, token):
    request.session['two_factor_verified'] = True
    print("2FA verification successful")

# Generate backup codes
backup_codes = totp.generate_backup_codes(user, count=10)
# Display these to user once, they're one-time use!

# Verify backup code
if totp.verify_backup_code(user, code):
    print("Backup code valid")

# Get TOTP status
status = totp.get_totp_status(user)
print(f"2FA enabled: {status['enabled']}")
print(f"Backup codes remaining: {status['backup_codes_remaining']}")

# Disable TOTP
totp.disable_totp_for_user(user)
```

### SMS Two-Factor Authentication

```python
from auth.two_factor import sms

# Create SMS device
device = sms.create_sms_device(user, phone_number='+15551234567')

# Send verification code
code = sms.send_verification_code(user, phone_number='+15551234567')
print(f"Code sent: {code}")

# Verify and confirm device
if sms.confirm_sms_device(device, user_entered_code):
    print("SMS 2FA enabled successfully")

# Send login code
if sms.send_login_code(user):
    print("Login code sent")

# Verify SMS code during login
if sms.verify_sms_for_user(user, code):
    request.session['two_factor_verified'] = True
    print("SMS verification successful")

# Check rate limit
if sms.rate_limit_check(user, phone_number):
    print("Too many SMS requests, please wait")

# Get SMS status
status = sms.get_sms_status(user)
print(f"SMS 2FA enabled: {status['enabled']}")

# Disable SMS
sms.disable_sms_for_user(user)
```

## Security Best Practices

### 1. Password Security
- Uses Django's built-in password hashing (PBKDF2 by default)
- Password validation enforced via Django's validators
- Secure password reset with time-limited tokens

### 2. Session Security
- CSRF protection enabled by default
- Secure session cookies in production
- Session expiry configuration
- "Remember me" functionality with session timeout

### 3. Token Security
- URL-safe random tokens for email verification and password reset
- Time-limited tokens (24 hours for email, 1 hour for password reset)
- One-time use tokens

### 4. OAuth2 Security
- State parameter for CSRF protection
- Token refresh support
- Secure token storage

### 5. Two-Factor Authentication
- TOTP uses industry-standard algorithm (RFC 6238)
- Backup codes are hashed before storage
- SMS rate limiting to prevent abuse
- Limited verification attempts

### 6. Database Security
- UUID primary keys (prevents enumeration)
- Indexed fields for performance
- Proper cascade deletion
- JSON fields for flexible data storage

## API Reference

### Models

#### User
- `email`: EmailField (unique, required)
- `first_name`: CharField (optional)
- `last_name`: CharField (optional)
- `is_verified`: BooleanField (email verified)
- `two_factor_enabled`: BooleanField
- `phone_number`: CharField (for SMS 2FA)

#### SocialAccount
- `user`: ForeignKey to User
- `provider`: CharField (google, facebook, linkedin)
- `provider_user_id`: CharField
- `access_token`: TextField
- `refresh_token`: TextField
- `expires_at`: DateTimeField

#### Role
- `name`: CharField (unique)
- `display_name`: CharField
- `permissions`: JSONField (list of permission strings)

#### TOTPDevice
- `user`: ForeignKey to User
- `name`: CharField (device name)
- `secret`: CharField (base32 secret)
- `confirmed`: BooleanField

#### SMSDevice
- `user`: ForeignKey to User
- `phone_number`: CharField (E.164 format)
- `confirmed`: BooleanField

## Testing

```python
# test_auth.py
from django.test import TestCase
from auth.models import User
from auth.permissions.roles import create_role, assign_role, has_role

class AuthTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
    
    def test_user_creation(self):
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertTrue(self.user.check_password('testpass123'))
    
    def test_role_assignment(self):
        create_role('admin', 'Administrator')
        assign_role(self.user, 'admin')
        self.assertTrue(has_role(self.user, 'admin'))
```

## License

This module is part of the Ressources_traitdunion project.

## Support

For issues and questions, please refer to the main project documentation.

## Contributing

Contributions are welcome! Please follow the project's coding standards and include tests for new features.

## Changelog

### Version 1.0.0
- Initial release
- Custom User model with email authentication
- OAuth2 social authentication (Google, Facebook, LinkedIn)
- Role-based access control (RBAC)
- TOTP two-factor authentication
- SMS two-factor authentication
- Comprehensive permission classes
- Security best practices implemented
