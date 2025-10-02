from django.urls import path
from . import views

urlpatterns = [
    # User registration and authentication
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),
    
    # User profile management
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('profile/update/', views.UserUpdateView.as_view(), name='user-update'),
    path('profile/detail/', views.UserProfileDetailView.as_view(), name='user-profile-detail'),
    path('preferences/', views.UserPreferencesView.as_view(), name='user-preferences'),
    
    # Verification endpoints
    path('verify/email/send/', views.send_email_verification, name='send-email-verification'),
    path('verify/email/confirm/', views.verify_email, name='verify-email'),
    path('verify/phone/send/', views.send_phone_verification, name='send-phone-verification'),
    path('verify/phone/confirm/', views.verify_phone, name='verify-phone'),
    path('verify/documents/upload/', views.upload_document, name='upload-document'),
    path('verify/status/', views.verification_status, name='verification-status'),
    
    # User dashboard and activity
    path('dashboard/', views.user_dashboard, name='user-dashboard'),
    path('activity/', views.user_activity, name='user-activity'),
    path('stats/', views.user_stats, name='user-stats'),
    
    # Password management
    path('change-password/', views.change_password, name='change-password'),
]