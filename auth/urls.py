"""URL configuration for auth module.

This module defines all URL patterns for authentication views including
registration, login, password reset, social authentication, and two-factor authentication.
"""

from django.urls import path

from . import views
from .social_auth import providers

app_name = 'auth'

urlpatterns = [
    # Registration & Login
    path('register/', views.RegisterView.as_view(), name='register'),
    path('register/complete/', views.RegistrationCompleteView.as_view(), name='registration_complete'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Email Verification
    path('verify-email/<str:token>/', views.VerifyEmailView.as_view(), name='verify_email'),
    
    # Password Reset
    path('password-reset/', views.PasswordResetRequestView.as_view(), name='password_reset_request'),
    path('password-reset/sent/', views.PasswordResetSentView.as_view(), name='password_reset_sent'),
    path('password-reset/<str:token>/', views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('password-reset/complete/', views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
    
    # Profile
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('profile/edit/', views.ProfileEditView.as_view(), name='profile_edit'),
    
    # Social Authentication
    path('login/<str:provider>/', providers.SocialLoginView.as_view(), name='social_login'),
    path('callback/<str:provider>/', providers.SocialCallbackView.as_view(), name='social_callback'),
    path('disconnect/<str:provider>/', providers.SocialDisconnectView.as_view(), name='social_disconnect'),
]
