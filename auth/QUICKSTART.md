# Quick Start Guide - Auth Module

## Installation & Setup (5 minutes)

### 1. Install Dependencies
```bash
pip install -r auth/requirements.txt
```

### 2. Configure Settings
```python
# settings.py

# Use custom User model
AUTH_USER_MODEL = 'auth.User'

# Add to INSTALLED_APPS
INSTALLED_APPS = [
    # ... default apps ...
    'auth',
]

# Email (for verification & password reset)
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'  # Dev
DEFAULT_FROM_EMAIL = 'noreply@yourapp.com'

# Optional: OAuth2 (for social login)
GOOGLE_OAUTH2_CLIENT_ID = 'your-client-id'
GOOGLE_OAUTH2_CLIENT_SECRET = 'your-client-secret'
```

### 3. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Add URLs
```python
# urls.py
from django.urls import path, include

urlpatterns = [
    path('auth/', include('auth.urls')),
    # ... your other URLs ...
]
```

### 5. Create Superuser
```bash
python manage.py createsuperuser
# Enter email and password when prompted
```

## Basic Usage (10 minutes)

### User Registration
```html
<!-- registration_form.html -->
<form method="post" action="{% url 'auth:register' %}">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Register</button>
</form>
```

### User Login
```html
<!-- login_form.html -->
<form method="post" action="{% url 'auth:login' %}">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Login</button>
</form>
```

### Protected View
```python
from django.contrib.auth.decorators import login_required

@login_required
def my_view(request):
    return render(request, 'my_template.html')
```

## Advanced Features (30 minutes)

### 1. Role-Based Permissions
```python
# Create roles
from auth.permissions.roles import create_default_roles, assign_role

# Create default roles (admin, moderator, user)
create_default_roles()

# Assign role to user
assign_role(user, 'admin')

# Use in view
from auth.permissions.permissions import HasRoleMixin

class AdminView(HasRoleMixin, View):
    required_roles = ['admin']
    
    def get(self, request):
        return HttpResponse("Admin only")
```

### 2. OAuth2 Social Login
```html
<!-- Social login buttons -->
<a href="{% url 'auth:social_login' provider='google' %}">
    Login with Google
</a>
<a href="{% url 'auth:social_login' provider='facebook' %}">
    Login with Facebook
</a>
```

### 3. Two-Factor Authentication (TOTP)
```python
from auth.two_factor import totp

# Enable TOTP for user
device, uri = totp.create_totp_device(request.user)
qr_code = totp.generate_qr_code(uri)

# Show QR code to user, they scan it with authenticator app
# Then verify with code they enter
if totp.confirm_totp_device(device, user_entered_code):
    messages.success(request, "2FA enabled!")
```

### 4. Two-Factor Authentication (SMS)
```python
from auth.two_factor import sms

# Send verification code
sms.send_verification_code(request.user, '+15551234567')

# Verify code
if sms.verify_sms_for_user(request.user, user_entered_code):
    messages.success(request, "Phone verified!")
```

## Testing Your Setup

### 1. Test User Registration
```bash
# Visit: http://localhost:8000/auth/register/
# Fill form and submit
# Check console for verification email
```

### 2. Test Login
```bash
# Visit: http://localhost:8000/auth/login/
# Enter credentials
# Should redirect to home page
```

### 3. Test Admin Interface
```bash
# Visit: http://localhost:8000/admin/
# Login with superuser credentials
# Navigate to Authentication section
```

## Common Issues & Solutions

### Issue: "No such table: auth_user"
**Solution:** Run migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Issue: "AUTH_USER_MODEL refers to model 'auth.User' that has not been installed"
**Solution:** Add 'auth' to INSTALLED_APPS in settings.py

### Issue: Emails not sending
**Solution:** Check EMAIL_BACKEND setting. Use console backend for development:
```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

### Issue: OAuth2 redirect error
**Solution:** 
1. Check OAuth2 credentials in settings
2. Add callback URL to OAuth provider settings: `http://localhost:8000/auth/callback/google/`

### Issue: Twilio SMS not working
**Solution:** 
1. Check Twilio credentials in settings
2. Verify phone number is in E.164 format (+15551234567)
3. Check Twilio account has SMS enabled

## Next Steps

1. **Customize Templates**: Create your own templates in `templates/auth/`
2. **Add More Providers**: Extend `social_auth/providers.py` for Twitter, GitHub, etc.
3. **Customize Permissions**: Create custom roles in `permissions/roles.py`
4. **Add Email Templates**: Create HTML email templates for better UX
5. **Add Tests**: Write tests for your authentication flows
6. **Enable HTTPS**: In production, always use HTTPS for security

## Production Checklist

Before deploying to production:

- [ ] Set `DEBUG = False`
- [ ] Configure proper email backend (not console)
- [ ] Use environment variables for secrets
- [ ] Enable HTTPS and set `SESSION_COOKIE_SECURE = True`
- [ ] Set proper `ALLOWED_HOSTS`
- [ ] Configure OAuth2 callback URLs for production domain
- [ ] Set up logging and monitoring
- [ ] Run security checks: `python manage.py check --deploy`
- [ ] Create backup strategy for database
- [ ] Set up rate limiting for authentication endpoints

## Documentation

- **Full Documentation**: See `auth/README.md`
- **Implementation Details**: See `auth/IMPLEMENTATION.md`
- **Django Docs**: https://docs.djangoproject.com/

## Support

For issues or questions:
1. Check the README.md for detailed documentation
2. Review the IMPLEMENTATION.md for technical details
3. Check Django documentation for framework-specific questions
4. Review provider documentation (Google, Facebook, LinkedIn, Twilio) for OAuth/SMS issues

## Example Project Structure

```
myproject/
├── manage.py
├── myproject/
│   ├── settings.py          # Configure AUTH_USER_MODEL here
│   ├── urls.py              # Include auth.urls
│   └── wsgi.py
├── auth/                    # This auth module
│   ├── models.py
│   ├── views.py
│   └── ...
└── templates/
    └── auth/                # Your custom templates (optional)
        ├── login.html
        ├── register.html
        └── ...
```

## Quick Reference

### URLs
- `/auth/register/` - User registration
- `/auth/login/` - User login
- `/auth/logout/` - User logout
- `/auth/profile/` - User profile
- `/auth/password-reset/` - Password reset request
- `/auth/login/google/` - Google OAuth2 login
- `/auth/login/facebook/` - Facebook OAuth2 login

### Common Code Snippets

**Check if user is verified:**
```python
if request.user.is_verified:
    # User has verified email
```

**Check user role:**
```python
from auth.permissions.roles import has_role
if has_role(request.user, 'admin'):
    # User is admin
```

**Get user permissions:**
```python
from auth.permissions.roles import get_user_permissions
permissions = get_user_permissions(request.user)
```

**Check 2FA status:**
```python
if request.user.two_factor_enabled:
    # 2FA is enabled
```

---

**Ready to start?** Run the 5-minute setup above and you'll have a production-ready authentication system!
