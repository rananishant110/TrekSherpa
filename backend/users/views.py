from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.db import transaction, models
import random
import string
from datetime import timedelta

from .models import User, UserProfile, UserVerification, UserDocument, UserActivity, UserPreferences
from .serializers import (
    UserSerializer, UserRegistrationSerializer, UserUpdateSerializer,
    UserProfileSerializer, UserVerificationSerializer, UserDocumentSerializer,
    UserActivitySerializer, UserPreferencesSerializer, UserDashboardSerializer,
    EmailVerificationSerializer, PhoneVerificationSerializer, VerificationCodeSerializer,
    PasswordChangeSerializer
)


class UserRegistrationView(generics.CreateAPIView):
    """API view for user registration"""
    
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        """Create a new user"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Create user profile and preferences
        UserProfile.objects.create(user=user)
        UserPreferences.objects.create(user=user)
        
        # Log registration activity
        UserActivity.objects.create(
            user=user,
            activity_type='registration',
            description=f'User registered as {user.role}',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response({
            'message': 'User created successfully',
            'user_id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role
        }, status=status.HTTP_201_CREATED)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """API view for user profile management"""
    
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        """Get current user"""
        return self.request.user


class UserUpdateView(generics.UpdateAPIView):
    """API view for updating user information"""
    
    serializer_class = UserUpdateSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        """Get current user"""
        return self.request.user
    
    def perform_update(self, serializer):
        """Update user and log activity"""
        user = self.get_object()
        serializer.save()
        
        # Log profile update activity
        UserActivity.objects.create(
            user=user,
            activity_type='profile_update',
            description='User updated profile information',
            ip_address=self.request.META.get('REMOTE_ADDR'),
            user_agent=self.request.META.get('HTTP_USER_AGENT', '')
        )


class UserProfileDetailView(generics.RetrieveUpdateAPIView):
    """API view for user profile details"""
    
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        """Get current user's profile"""
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile


class UserPreferencesView(generics.RetrieveUpdateAPIView):
    """API view for user preferences"""
    
    serializer_class = UserPreferencesSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        """Get current user's preferences"""
        preferences, created = UserPreferences.objects.get_or_create(user=self.request.user)
        return preferences


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_email_verification(request):
    """Send email verification code"""
    user = request.user
    email = request.data.get('email', user.email)
    
    if not email:
        return Response({'error': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Generate verification code
    code = ''.join(random.choices(string.digits, k=6))
    expires_at = timezone.now() + timedelta(minutes=15)
    
    # Create or update verification record
    verification, created = UserVerification.objects.get_or_create(
        user=user,
        verification_type='email',
        defaults={
            'verification_code': code,
            'expires_at': expires_at
        }
    )
    
    if not created:
        verification.verification_code = code
        verification.expires_at = expires_at
        verification.attempts = 0
        verification.save()
    
    # Send verification email
    try:
        send_mail(
            'TrekSherpa Email Verification',
            f'Your verification code is: {code}\n\nThis code will expire in 15 minutes.',
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
        
        # Log activity
        UserActivity.objects.create(
            user=user,
            activity_type='verification_sent',
            description='Email verification code sent',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response({
            'message': 'Verification code sent to your email',
            'expires_at': expires_at
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': 'Failed to send verification email'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_email(request):
    """Verify email with code"""
    user = request.user
    code = request.data.get('code')
    
    if not code:
        return Response({'error': 'Verification code is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        verification = UserVerification.objects.get(
            user=user,
            verification_type='email',
            verification_code=code
        )
        
        if verification.is_verified:
            return Response({'error': 'Email already verified'}, status=status.HTTP_400_BAD_REQUEST)
        
        if verification.is_expired():
            return Response({'error': 'Verification code expired'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not verification.can_attempt():
            return Response({'error': 'Maximum attempts exceeded'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify email
        verification.is_verified = True
        verification.verified_at = timezone.now()
        verification.save()
        
        # Update user verification status
        user.is_verified = True
        user.save()
        
        # Log activity
        UserActivity.objects.create(
            user=user,
            activity_type='verification_completed',
            description='Email verification completed',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response({
            'message': 'Email verified successfully'
        }, status=status.HTTP_200_OK)
        
    except UserVerification.DoesNotExist:
        return Response({'error': 'Invalid verification code'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_phone_verification(request):
    """Send phone verification code"""
    user = request.user
    phone = request.data.get('phone', user.phone)
    
    if not phone:
        return Response({'error': 'Phone number is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Generate verification code
    code = ''.join(random.choices(string.digits, k=6))
    expires_at = timezone.now() + timedelta(minutes=10)
    
    # Create or update verification record
    verification, created = UserVerification.objects.get_or_create(
        user=user,
        verification_type='phone',
        defaults={
            'verification_code': code,
            'expires_at': expires_at
        }
    )
    
    if not created:
        verification.verification_code = code
        verification.expires_at = expires_at
        verification.attempts = 0
        verification.save()
    
    # TODO: Integrate with SMS service (Twilio, etc.)
    # For now, just log the code
    print(f"SMS verification code for {phone}: {code}")
    
    # Log activity
    UserActivity.objects.create(
        user=user,
        activity_type='verification_sent',
        description='Phone verification code sent',
        ip_address=request.META.get('REMOTE_ADDR'),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )
    
    return Response({
        'message': 'Verification code sent to your phone',
        'expires_at': expires_at
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_phone(request):
    """Verify phone with code"""
    user = request.user
    code = request.data.get('code')
    
    if not code:
        return Response({'error': 'Verification code is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        verification = UserVerification.objects.get(
            user=user,
            verification_type='phone',
            verification_code=code
        )
        
        if verification.is_verified:
            return Response({'error': 'Phone already verified'}, status=status.HTTP_400_BAD_REQUEST)
        
        if verification.is_expired():
            return Response({'error': 'Verification code expired'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not verification.can_attempt():
            return Response({'error': 'Maximum attempts exceeded'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify phone
        verification.is_verified = True
        verification.verified_at = timezone.now()
        verification.save()
        
        # Log activity
        UserActivity.objects.create(
            user=user,
            activity_type='verification_completed',
            description='Phone verification completed',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response({
            'message': 'Phone verified successfully'
        }, status=status.HTTP_200_OK)
        
    except UserVerification.DoesNotExist:
        return Response({'error': 'Invalid verification code'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_document(request):
    """Upload verification document"""
    user = request.user
    document_type = request.data.get('document_type')
    document_file = request.FILES.get('document_file')
    document_name = request.data.get('document_name', '')
    
    if not document_type or not document_file:
        return Response({
            'error': 'Document type and file are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Create document record
    document = UserDocument.objects.create(
        user=user,
        document_type=document_type,
        document_file=document_file,
        document_name=document_name
    )
    
    # Log activity
    UserActivity.objects.create(
        user=user,
        activity_type='document_uploaded',
        description=f'Document uploaded: {document_type}',
        ip_address=request.META.get('REMOTE_ADDR'),
        user_agent=request.META.get('HTTP_USER_AGENT', '')
    )
    
    serializer = UserDocumentSerializer(document)
    return Response({
        'message': 'Document uploaded successfully',
        'document': serializer.data
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def verification_status(request):
    """Get user verification status"""
    user = request.user
    verifications = user.verifications.all()
    
    status_data = {
        'email_verified': verifications.filter(verification_type='email', is_verified=True).exists(),
        'phone_verified': verifications.filter(verification_type='phone', is_verified=True).exists(),
        'documents_verified': user.documents.filter(is_verified=True).exists(),
        'documents_pending': user.documents.filter(is_verified=False).count(),
        'overall_verified': user.is_verified
    }
    
    return Response(status_data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_dashboard(request):
    """Get user dashboard data"""
    try:
        user = request.user
        
        # Import required models
        from bookings.models import Booking
        from eco_rewards.models import TrashCollection
        
        # Calculate user statistics
        total_bookings = Booking.objects.filter(user=user).count()
        completed_treks = Booking.objects.filter(user=user, status='completed').count()
        pending_bookings = Booking.objects.filter(user=user, status='pending').count()
        
        # Calculate eco points from trash collections
        trash_collections = TrashCollection.objects.filter(user=user, status='verified')
        total_eco_points = sum(collection.points_earned for collection in trash_collections)
        
        # Get recent activity - ensure it's a list
        recent_activity = list(user.activities.all().order_by('-created_at')[:10])
        
        # Get verification status - ensure all are lists
        verifications = list(user.verifications.all())
        documents = list(user.documents.all())
        verification_status = {
            'email_verified': any(v.verification_type == 'email' and v.is_verified for v in verifications),
            'phone_verified': any(v.verification_type == 'phone' and v.is_verified for v in verifications),
            'documents_verified': any(d.is_verified for d in documents),
        }
        
        # Calculate overall verification status
        verification_count = sum(verification_status.values())
        verification_percentage = int((verification_count / 3) * 100)
        
        # Calculate profile completion
        total_fields = 8
        completed_fields = 0
        if user.username: completed_fields += 1
        if user.email: completed_fields += 1
        if user.first_name: completed_fields += 1
        if user.last_name: completed_fields += 1
        if user.phone: completed_fields += 1
        if user.date_of_birth: completed_fields += 1
        if user.emergency_contact_name: completed_fields += 1
        if user.emergency_contact_phone: completed_fields += 1
        profile_completion = int((completed_fields / total_fields) * 100)
        
        # Get upcoming bookings
        upcoming_bookings = Booking.objects.filter(
            user=user, 
            status__in=['pending', 'confirmed']
        ).order_by('trek_date')[:3]
        
        # Calculate achievements
        achievements = []
        if total_bookings >= 1:
            achievements.append({'name': 'First Trek', 'description': 'Completed your first booking', 'icon': '🎯'})
        if total_bookings >= 5:
            achievements.append({'name': 'Trek Enthusiast', 'description': 'Completed 5+ treks', 'icon': '🏔️'})
        if total_eco_points >= 100:
            achievements.append({'name': 'Eco Warrior', 'description': 'Earned 100+ eco points', 'icon': '🌱'})
        if profile_completion >= 100:
            achievements.append({'name': 'Profile Master', 'description': 'Completed your profile', 'icon': '⭐'})
        if verification_percentage >= 100:
            achievements.append({'name': 'Verified User', 'description': 'Completed all verifications', 'icon': '✅'})
        
        # Calculate monthly stats
        from datetime import datetime, timedelta
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        monthly_bookings = Booking.objects.filter(
            user=user,
            created_at__year=current_year,
            created_at__month=current_month
        ).count()
        
        monthly_eco_points = TrashCollection.objects.filter(
            user=user,
            status='verified',
            created_at__year=current_year,
            created_at__month=current_month
        ).aggregate(total=models.Sum('points_earned'))['total'] or 0
        
        user_stats = {
            'total_bookings': total_bookings,
            'completed_treks': completed_treks,
            'pending_bookings': pending_bookings,
            'eco_points': total_eco_points,
            'profile_completion': profile_completion,
            'verification_percentage': verification_percentage,
            'monthly_bookings': monthly_bookings,
            'monthly_eco_points': monthly_eco_points,
            'achievements_count': len(achievements)
        }
        
        # Convert upcoming bookings to list to avoid RelatedManager issues
        upcoming_bookings_list = list(upcoming_bookings)
        
        # Serialize recent activity manually to avoid RelatedManager issues
        recent_activity_data = []
        for activity in recent_activity:
            activity_dict = {
                'id': str(activity.id),
                'activity_type': activity.activity_type,
                'description': activity.description,
                'metadata': activity.metadata,
                'ip_address': activity.ip_address,
                'created_at': activity.created_at.isoformat()
            }
            recent_activity_data.append(activity_dict)
        
        # Create upcoming bookings data safely
        upcoming_bookings_data = []
        for booking in upcoming_bookings_list:
            # Safely access trek name
            trek_name = 'Unknown Trek'
            if booking.trek:
                try:
                    trek_name = str(booking.trek.name)
                except Exception as e:
                    trek_name = 'Unknown Trek'
            
            # Safely handle participants - convert RelatedManager to count
            participants_count = booking.participants.count() if hasattr(booking.participants, 'count') else 0
            
            booking_data = {
                'id': booking.id,
                'trek_name': trek_name,
                'trek_date': booking.trek_date,
                'status': booking.status,
                'participants': participants_count
            }
            upcoming_bookings_data.append(booking_data)
        
        # Create quick actions list
        quick_actions = [
            {'name': 'Book a Trek', 'description': 'Discover and book new treks', 'icon': '🏔️', 'link': '/treks'},
            {'name': 'View Bookings', 'description': 'Manage your bookings', 'icon': '📋', 'link': '/bookings'},
            {'name': 'Eco Activities', 'description': 'Track your environmental impact', 'icon': '🌱', 'link': '/eco-rewards'},
            {'name': 'Find Guides', 'description': 'Browse verified guides', 'icon': '👨‍🏫', 'link': '/guides'},
            {'name': 'Complete Profile', 'description': 'Finish your profile setup', 'icon': '👤', 'link': '/profile'},
            {'name': 'Payment History', 'description': 'View your transactions', 'icon': '💳', 'link': '/payments'}
        ]
        
        dashboard_data = {
            'user_stats': user_stats,
            'recent_activity': recent_activity_data,
            'verification_status': verification_status,
            'upcoming_bookings': upcoming_bookings_data,
            'achievements': achievements,
            'quick_actions': quick_actions
        }
        
        return Response(dashboard_data, status=status.HTTP_200_OK)
    
    except Exception as e:
        import traceback
        print(f"Dashboard error: {str(e)}")
        print(traceback.format_exc())
        return Response({
            'error': 'Failed to load dashboard data',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_activity(request):
    """Get user activity log"""
    user = request.user
    activities = user.activities.all()[:50]  # Last 50 activities
    serializer = UserActivitySerializer(activities, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    """Change user password"""
    user = request.user
    serializer = PasswordChangeSerializer(data=request.data)
    
    if serializer.is_valid():
        old_password = serializer.validated_data['old_password']
        new_password = serializer.validated_data['new_password']
        
        # Verify old password
        if not user.check_password(old_password):
            return Response({
                'error': 'Current password is incorrect'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Set new password
        user.set_password(new_password)
        user.save()
        
        # Log activity
        UserActivity.objects.create(
            user=user,
            activity_type='password_changed',
            description='Password changed successfully',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response({
            'message': 'Password changed successfully'
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_stats(request):
    """API view for user statistics"""
    user = request.user
    
    # Calculate user statistics
    stats = {
        'user_id': user.id,
        'username': user.username,
        'full_name': user.get_full_name(),
        'role': user.role,
        'is_verified': user.is_verified,
        'date_joined': user.date_joined,
        'last_login': user.last_login,
        'profile_completion': 0,  # TODO: Calculate
        'total_activities': user.activities.count(),
    }
    
    # Add role-specific statistics
    if user.role == 'guide':
        try:
            guide = user.guide_profile
            stats.update({
                'guide_rating': guide.rating,
                'total_reviews': guide.total_reviews,
                'completed_treks': guide.completed_treks,
                'is_guide_verified': guide.is_verified,
            })
        except:
            pass
    
    return Response(stats, status=status.HTTP_200_OK)