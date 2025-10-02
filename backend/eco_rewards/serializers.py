from rest_framework import serializers
from .models import (
    EcoActivity, TrashCollection, WasteItem, CollectionPhoto,
    EcoReward, EnvironmentalImpact
)


class EcoActivitySerializer(serializers.ModelSerializer):
    """Serializer for EcoActivity"""
    
    class Meta:
        model = EcoActivity
        fields = [
            'id', 'name', 'description', 'points_per_activity',
            'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class WasteItemSerializer(serializers.ModelSerializer):
    """Serializer for WasteItem"""
    
    class Meta:
        model = WasteItem
        fields = [
            'id', 'item_type', 'quantity', 'weight', 'description'
        ]
        read_only_fields = ['id']


class CollectionPhotoSerializer(serializers.ModelSerializer):
    """Serializer for CollectionPhoto"""
    
    class Meta:
        model = CollectionPhoto
        fields = ['id', 'image', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_at']


class TrashCollectionSerializer(serializers.ModelSerializer):
    """Serializer for TrashCollection"""
    
    eco_activity = EcoActivitySerializer(read_only=True)
    waste_items = WasteItemSerializer(many=True, read_only=True)
    photos = CollectionPhotoSerializer(many=True, read_only=True)
    user_name = serializers.SerializerMethodField()
    
    class Meta:
        model = TrashCollection
        fields = [
            'id', 'user', 'user_name', 'trek', 'eco_activity',
            'date_collected', 'weight_kg', 'number_of_items',
            'waste_items', 'notes', 'is_verified', 'verified_by',
            'verification_date', 'points_earned', 'photos',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'is_verified', 'verified_by',
            'verification_date', 'points_earned', 'created_at', 'updated_at'
        ]
    
    def get_user_name(self, obj):
        """Get user's full name"""
        return obj.user.get_full_name() or obj.user.username


class EcoRewardSerializer(serializers.ModelSerializer):
    """Serializer for EcoReward"""
    
    class Meta:
        model = EcoReward
        fields = [
            'id', 'name', 'description', 'points_required',
            'discount_percentage', 'coupon_code', 'is_active',
            'valid_until', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class EnvironmentalImpactSerializer(serializers.ModelSerializer):
    """Serializer for EnvironmentalImpact"""
    
    class Meta:
        model = EnvironmentalImpact
        fields = [
            'id', 'total_trash_collected_kg', 'total_points_awarded',
            'last_updated'
        ]
        read_only_fields = ['id', 'last_updated']
