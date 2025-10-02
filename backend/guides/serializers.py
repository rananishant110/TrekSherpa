from rest_framework import serializers
from .models import Guide, GuideAvailability, GuideReview


class GuideAvailabilitySerializer(serializers.ModelSerializer):
    """Serializer for Guide Availability"""
    
    class Meta:
        model = GuideAvailability
        fields = [
            'id', 'date', 'is_available', 'max_bookings', 'current_bookings', 'notes'
        ]
        read_only_fields = ['id']


class GuideReviewSerializer(serializers.ModelSerializer):
    """Serializer for Guide Reviews"""
    
    reviewer_name = serializers.CharField(source='reviewer.get_full_name', read_only=True)
    reviewer_username = serializers.CharField(source='reviewer.username', read_only=True)
    
    class Meta:
        model = GuideReview
        fields = [
            'id', 'guide', 'reviewer', 'reviewer_name', 'reviewer_username',
            'rating', 'title', 'comment', 'trek_date', 'is_verified', 'created_at'
        ]
        read_only_fields = ['id', 'reviewer', 'is_verified', 'created_at']


class GuideListSerializer(serializers.ModelSerializer):
    """Serializer for Guide list view (minimal data)"""
    
    guide_name = serializers.CharField(source='user.get_full_name', read_only=True)
    guide_username = serializers.CharField(source='user.username', read_only=True)
    languages_display = serializers.SerializerMethodField()
    specializations_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Guide
        fields = [
            'id', 'guide_name', 'guide_username', 'phone', 'experience_years',
            'rating', 'total_reviews', 'languages', 'languages_display',
            'specializations', 'specializations_display', 'is_verified',
            'verification_status', 'is_active'
        ]
        read_only_fields = ['id', 'rating', 'total_reviews']
    
    def get_languages_display(self, obj):
        """Display languages as a readable string"""
        return ', '.join(obj.languages) if obj.languages else 'None'
    
    def get_specializations_display(self, obj):
        """Display specializations as a readable string"""
        return ', '.join(obj.specializations) if obj.specializations else 'None'


class GuideDetailSerializer(serializers.ModelSerializer):
    """Serializer for Guide detail view (full data)"""
    
    guide_name = serializers.CharField(source='user.get_full_name', read_only=True)
    guide_username = serializers.CharField(source='user.username', read_only=True)
    guide_email = serializers.CharField(source='user.email', read_only=True)
    availability = GuideAvailabilitySerializer(many=True, read_only=True)
    reviews = GuideReviewSerializer(many=True, read_only=True)
    
    class Meta:
        model = Guide
        fields = [
            'id', 'user', 'guide_name', 'guide_username', 'guide_email',
            'bio', 'phone', 'experience_years', 'languages', 'specializations',
            'certifications', 'rating', 'total_reviews', 'completed_treks',
            'response_time_hours', 'is_verified', 'verification_status',
            'verification_notes', 'is_active', 'availability', 'reviews',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'rating', 'total_reviews', 'completed_treks', 'created_at', 'updated_at'
        ]


class GuideCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating and updating guides"""
    
    class Meta:
        model = Guide
        fields = [
            'bio', 'phone', 'experience_years', 'languages', 'specializations',
            'certifications', 'is_active'
        ]
    
    def validate_experience_years(self, value):
        """Validate experience years"""
        if value < 0:
            raise serializers.ValidationError("Experience years cannot be negative")
        if value > 50:
            raise serializers.ValidationError("Experience years seems unrealistic")
        return value


class GuideAvailabilityCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating and updating guide availability"""
    
    class Meta:
        model = GuideAvailability
        fields = ['date', 'is_available', 'max_bookings', 'notes']
    
    def validate_date(self, value):
        """Validate availability date"""
        from django.utils import timezone
        if value < timezone.now().date():
            raise serializers.ValidationError("Cannot set availability for past dates")
        return value
    
    def validate_max_bookings(self, value):
        """Validate max bookings"""
        if value <= 0:
            raise serializers.ValidationError("Max bookings must be greater than 0")
        return value
