from rest_framework import serializers
from .models import Trek, TrekImage, TrekReview


class TrekImageSerializer(serializers.ModelSerializer):
    """Serializer for Trek Images"""
    
    class Meta:
        model = TrekImage
        fields = ['id', 'image', 'caption', 'is_primary', 'order']
        read_only_fields = ['id']


class TrekReviewSerializer(serializers.ModelSerializer):
    """Serializer for Trek Reviews"""
    
    reviewer_name = serializers.CharField(source='reviewer.get_full_name', read_only=True)
    reviewer_username = serializers.CharField(source='reviewer.username', read_only=True)
    
    class Meta:
        model = TrekReview
        fields = [
            'id', 'trek', 'reviewer', 'reviewer_name', 'reviewer_username',
            'rating', 'title', 'comment', 'trek_date', 'is_verified', 'created_at'
        ]
        read_only_fields = ['id', 'reviewer', 'is_verified', 'created_at']


class TrekListSerializer(serializers.ModelSerializer):
    """Serializer for Trek list view (minimal data)"""
    
    primary_image = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()
    total_reviews = serializers.SerializerMethodField()
    
    class Meta:
        model = Trek
        fields = [
            'id', 'name', 'location', 'state', 'region', 'difficulty',
            'duration_days', 'altitude', 'price_per_person', 'group_size_min',
            'group_size_max', 'best_season', 'primary_image', 'average_rating',
            'total_reviews', 'is_active'
        ]
        read_only_fields = ['id', 'average_rating', 'total_reviews']
    
    def get_primary_image(self, obj):
        """Get primary image URL"""
        primary_image = obj.images.filter(is_primary=True).first()
        if primary_image and primary_image.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(primary_image.image.url)
            return primary_image.image.url
        return None
    
    def get_average_rating(self, obj):
        """Calculate average rating from reviews"""
        reviews = obj.reviews.filter(is_verified=True)
        if reviews.exists():
            return round(reviews.aggregate(avg_rating=serializers.Avg('rating'))['avg_rating'], 1)
        return None
    
    def get_total_reviews(self, obj):
        """Get total number of verified reviews"""
        return obj.reviews.filter(is_verified=True).count()


class TrekDetailSerializer(serializers.ModelSerializer):
    """Serializer for Trek detail view (full data)"""
    
    images = TrekImageSerializer(many=True, read_only=True)
    reviews = TrekReviewSerializer(many=True, read_only=True)
    average_rating = serializers.SerializerMethodField()
    total_reviews = serializers.SerializerMethodField()
    
    class Meta:
        model = Trek
        fields = [
            'id', 'name', 'location', 'state', 'region', 'latitude', 'longitude',
            'altitude', 'difficulty', 'duration_days', 'best_season', 'price_per_person',
            'group_size_min', 'group_size_max', 'description', 'highlights', 'itinerary',
            'required_gear', 'safety_guidelines', 'images', 'reviews', 'average_rating',
            'total_reviews', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'average_rating', 'total_reviews', 'created_at', 'updated_at']
    
    def get_average_rating(self, obj):
        """Calculate average rating from reviews"""
        reviews = obj.reviews.filter(is_verified=True)
        if reviews.exists():
            return round(reviews.aggregate(avg_rating=serializers.Avg('rating'))['avg_rating'], 1)
        return None
    
    def get_total_reviews(self, obj):
        """Get total number of verified reviews"""
        return obj.reviews.filter(is_verified=True).count()


class TrekCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating and updating treks"""
    
    images = TrekImageSerializer(many=True, required=False)
    
    class Meta:
        model = Trek
        fields = [
            'name', 'location', 'state', 'region', 'latitude', 'longitude',
            'altitude', 'difficulty', 'duration_days', 'best_season', 'price_per_person',
            'group_size_min', 'group_size_max', 'description', 'highlights', 'itinerary',
            'required_gear', 'safety_guidelines', 'is_active', 'images'
        ]
    
    def create(self, validated_data):
        """Create trek with images"""
        images_data = validated_data.pop('images', [])
        trek = Trek.objects.create(**validated_data)
        
        for image_data in images_data:
            TrekImage.objects.create(trek=trek, **image_data)
        
        return trek
    
    def update(self, instance, validated_data):
        """Update trek with images"""
        images_data = validated_data.pop('images', [])
        
        # Update trek fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update images if provided
        if images_data:
            # Clear existing images
            instance.images.all().delete()
            # Create new images
            for image_data in images_data:
                TrekImage.objects.create(trek=instance, **image_data)
        
        return instance
