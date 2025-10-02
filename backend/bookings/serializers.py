from rest_framework import serializers
from .models import Booking, BookingParticipant, BookingMessage


class BookingParticipantSerializer(serializers.ModelSerializer):
    """Serializer for Booking Participants"""
    
    class Meta:
        model = BookingParticipant
        fields = [
            'id', 'name', 'age', 'phone', 'email', 'emergency_contact_name',
            'emergency_contact_phone', 'medical_conditions', 'dietary_restrictions'
        ]
        read_only_fields = ['id']


class BookingMessageSerializer(serializers.ModelSerializer):
    """Serializer for Booking Messages"""
    
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    sender_username = serializers.CharField(source='sender.username', read_only=True)
    
    class Meta:
        model = BookingMessage
        fields = [
            'id', 'sender', 'sender_name', 'sender_username', 'message',
            'is_read', 'created_at'
        ]
        read_only_fields = ['id', 'sender', 'is_read', 'created_at']


class BookingListSerializer(serializers.ModelSerializer):
    """Serializer for Booking list view (minimal data)"""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    trek_name = serializers.CharField(source='trek.name', read_only=True)
    guide_name = serializers.CharField(source='guide.user.get_full_name', read_only=True)
    
    # Include full guide and trek data
    guide = serializers.SerializerMethodField()
    trek = serializers.SerializerMethodField()
    
    def get_guide(self, obj):
        if obj.guide:
            return {
                'id': obj.guide.id,
                'user': {
                    'first_name': obj.guide.user.first_name,
                    'last_name': obj.guide.user.last_name,
                    'username': obj.guide.user.username
                },
                'rating': obj.guide.rating,
                'total_reviews': obj.guide.total_reviews
            }
        return None
    
    def get_trek(self, obj):
        return {
            'id': obj.trek.id,
            'name': obj.trek.name,
            'location': obj.trek.location,
            'difficulty': obj.trek.difficulty,
            'duration_days': obj.trek.duration_days,
            'price_per_person': str(obj.trek.price_per_person)
        }
    
    class Meta:
        model = Booking
        fields = [
            'id', 'booking_id', 'user', 'user_name', 'trek', 'trek_name',
            'guide', 'guide_name', 'booking_date', 'trek_date', 'group_size',
            'status', 'payment_status', 'total_amount', 'final_amount', 'created_at'
        ]
        read_only_fields = ['id', 'booking_id', 'created_at']


class BookingDetailSerializer(serializers.ModelSerializer):
    """Serializer for Booking detail view (full data)"""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    trek_name = serializers.CharField(source='trek.name', read_only=True)
    guide_name = serializers.CharField(source='guide.user.get_full_name', read_only=True)
    participants = BookingParticipantSerializer(many=True, read_only=True)
    messages = BookingMessageSerializer(many=True, read_only=True)
    
    class Meta:
        model = Booking
        fields = [
            'id', 'booking_id', 'user', 'user_name', 'user_email', 'trek', 'trek_name',
            'guide', 'guide_name', 'booking_date', 'trek_date', 'group_size',
            'total_amount', 'eco_discount', 'final_amount', 'status', 'payment_status',
            'payment_id', 'payment_method', 'payment_date', 'special_requests',
            'emergency_contacts', 'cancellation_reason', 'cancellation_date',
            'refund_amount', 'participants', 'messages', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'booking_id', 'payment_date', 'cancellation_date', 'created_at', 'updated_at'
        ]


class BookingCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating bookings"""
    
    participants = BookingParticipantSerializer(many=True)
    
    class Meta:
        model = Booking
        fields = [
            'trek', 'guide', 'booking_date', 'trek_date', 'group_size',
            'special_requests', 'emergency_contacts', 'participants'
        ]
    
    def validate_trek_date(self, value):
        """Validate trek date"""
        from django.utils import timezone
        if value < timezone.now().date():
            raise serializers.ValidationError("Cannot book treks for past dates")
        return value
    
    def validate_group_size(self, value):
        """Validate group size"""
        if value <= 0:
            raise serializers.ValidationError("Group size must be greater than 0")
        return value
    
    def create(self, validated_data):
        """Create booking with participants"""
        participants_data = validated_data.pop('participants')
        booking = Booking.objects.create(**validated_data)
        
        for participant_data in participants_data:
            BookingParticipant.objects.create(booking=booking, **participant_data)
        
        return booking


class BookingUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating bookings"""
    
    class Meta:
        model = Booking
        fields = [
            'status', 'special_requests', 'emergency_contacts',
            'cancellation_reason'
        ]
    
    def validate_status(self, value):
        """Validate status transitions"""
        instance = self.instance
        if instance and instance.status == 'cancelled':
            raise serializers.ValidationError("Cannot modify cancelled bookings")
        return value


class BookingMessageCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating booking messages"""
    
    class Meta:
        model = BookingMessage
        fields = ['message']
    
    def create(self, validated_data):
        """Create message with sender"""
        validated_data['sender'] = self.context['request'].user
        return super().create(validated_data)
