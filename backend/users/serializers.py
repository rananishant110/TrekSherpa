from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import User, UserProfile, UserVerification, UserDocument, UserActivity, UserPreferences


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone', 'date_of_birth', 'role'
        ]
    
    def validate(self, attrs):
        """Validate password confirmation"""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def validate_password(self, value):
        """Validate password strength"""
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value
    
    def create(self, validated_data):
        """Create a new user"""
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user data"""
    
    profile_completion = serializers.SerializerMethodField()
    verification_status = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'phone',
            'role', 'profile_picture', 'date_of_birth', 'is_verified',
            'emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relation',
            'created_at', 'updated_at', 'profile_completion', 'verification_status'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_verified']
    
    def get_profile_completion(self, obj):
        """Calculate profile completion percentage"""
        total_fields = 8  # username, email, first_name, last_name, phone, date_of_birth, emergency_contact_name, emergency_contact_phone
        completed_fields = 0
        
        if obj.username: completed_fields += 1
        if obj.email: completed_fields += 1
        if obj.first_name: completed_fields += 1
        if obj.last_name: completed_fields += 1
        if obj.phone: completed_fields += 1
        if obj.date_of_birth: completed_fields += 1
        if obj.emergency_contact_name: completed_fields += 1
        if obj.emergency_contact_phone: completed_fields += 1
        
        return int((completed_fields / total_fields) * 100)
    
    def get_verification_status(self, obj):
        """Get user verification status"""
        verifications = obj.verifications.all()
        return {
            'email_verified': verifications.filter(verification_type='email', is_verified=True).exists(),
            'phone_verified': verifications.filter(verification_type='phone', is_verified=True).exists(),
            'documents_verified': obj.documents.filter(is_verified=True).exists(),
        }


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user data"""
    
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'phone', 'date_of_birth',
            'emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relation'
        ]
    
    def validate_phone(self, value):
        """Validate phone number format"""
        if value and not value.startswith('+'):
            raise serializers.ValidationError("Phone number must start with country code (e.g., +91)")
        return value


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile"""
    
    class Meta:
        model = UserProfile
        fields = [
            'bio', 'location', 'interests', 'experience_level',
            'languages', 'medical_conditions', 'dietary_restrictions'
        ]
    
    def validate_languages(self, value):
        """Validate languages list"""
        if not isinstance(value, list):
            raise serializers.ValidationError("Languages must be a list")
        return value
    
    def validate_interests(self, value):
        """Validate interests list"""
        if not isinstance(value, list):
            raise serializers.ValidationError("Interests must be a list")
        return value


class UserVerificationSerializer(serializers.ModelSerializer):
    """Serializer for user verification"""
    
    class Meta:
        model = UserVerification
        fields = [
            'id', 'verification_type', 'is_verified', 'verified_at',
            'expires_at', 'attempts', 'max_attempts', 'created_at'
        ]
        read_only_fields = ['id', 'is_verified', 'verified_at', 'attempts', 'created_at']


class UserDocumentSerializer(serializers.ModelSerializer):
    """Serializer for user documents"""
    
    class Meta:
        model = UserDocument
        fields = [
            'id', 'document_type', 'document_file', 'document_name',
            'is_verified', 'verified_at', 'verification_notes', 'created_at'
        ]
        read_only_fields = ['id', 'is_verified', 'verified_at', 'created_at']


class UserActivitySerializer(serializers.ModelSerializer):
    """Serializer for user activity"""
    
    class Meta:
        model = UserActivity
        fields = [
            'id', 'activity_type', 'description', 'metadata',
            'ip_address', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class UserPreferencesSerializer(serializers.ModelSerializer):
    """Serializer for user preferences"""
    
    class Meta:
        model = UserPreferences
        fields = [
            'language', 'timezone', 'email_notifications', 'sms_notifications',
            'push_notifications', 'marketing_emails', 'profile_visibility'
        ]


class UserDashboardSerializer(serializers.Serializer):
    """Serializer for user dashboard data"""
    
    user_stats = serializers.DictField()
    recent_activity = UserActivitySerializer(many=True)
    verification_status = serializers.DictField()
    profile_completion = serializers.IntegerField()
    upcoming_bookings = serializers.ListField()
    achievements = serializers.ListField()


class EmailVerificationSerializer(serializers.Serializer):
    """Serializer for email verification"""
    email = serializers.EmailField()


class PhoneVerificationSerializer(serializers.Serializer):
    """Serializer for phone verification"""
    phone = serializers.CharField(max_length=15)


class VerificationCodeSerializer(serializers.Serializer):
    """Serializer for verification code"""
    code = serializers.CharField(max_length=10)


class PasswordChangeSerializer(serializers.Serializer):
    """Serializer for password change"""
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    new_password_confirm = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        """Validate password change"""
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords don't match")
        return attrs
    
    def validate_new_password(self, value):
        """Validate new password strength"""
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value