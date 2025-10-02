from rest_framework import generics, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
import uuid

from .models import Booking, BookingMessage
from .serializers import (
    BookingListSerializer, BookingDetailSerializer, BookingCreateSerializer,
    BookingUpdateSerializer, BookingMessageCreateSerializer
)
from treks.models import Trek
from guides.models import Guide


class BookingListView(generics.ListAPIView):
    """API view for listing user's bookings"""
    
    serializer_class = BookingListSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'trek_date', 'status']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Get bookings for the current user"""
        return Booking.objects.filter(user=self.request.user).select_related(
            'trek', 'guide__user'
        )


class BookingDetailView(generics.RetrieveAPIView):
    """API view for retrieving a single booking"""
    
    serializer_class = BookingDetailSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get bookings for the current user"""
        return Booking.objects.filter(user=self.request.user).select_related(
            'trek', 'guide__user'
        ).prefetch_related('participants', 'messages__sender')


class BookingCreateView(generics.CreateAPIView):
    """API view for creating new bookings"""
    
    serializer_class = BookingCreateSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        """Create booking with current user"""
        serializer.save(user=self.request.user)


class BookingUpdateView(generics.UpdateAPIView):
    """API view for updating bookings"""
    
    serializer_class = BookingUpdateSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get bookings for the current user"""
        return Booking.objects.filter(user=self.request.user)


class BookingMessageListView(generics.ListAPIView):
    """API view for listing booking messages"""
    
    serializer_class = BookingMessageCreateSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at']
    ordering = ['created_at']
    
    def get_queryset(self):
        """Get messages for a specific booking"""
        booking_id = self.kwargs.get('booking_id')
        booking = get_object_or_404(Booking, id=booking_id, user=self.request.user)
        return BookingMessage.objects.filter(booking=booking).select_related('sender')


class BookingMessageCreateView(generics.CreateAPIView):
    """API view for creating booking messages"""
    
    serializer_class = BookingMessageCreateSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        """Create message with current user as sender"""
        booking_id = self.kwargs.get('booking_id')
        booking = get_object_or_404(Booking, id=booking_id, user=self.request.user)
        serializer.save(sender=self.request.user, booking=booking)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_booking_with_guide(request):
    """Create a booking with automatic guide assignment"""
    try:
        data = request.data
        trek_id = data.get('trek_id')
        trek_date = data.get('trek_date')
        group_size = data.get('group_size', 1)
        special_requests = data.get('special_requests', '')
        
        # Validate required fields
        if not trek_id or not trek_date:
            return Response({
                'error': 'trek_id and trek_date are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get trek
        trek = get_object_or_404(Trek, id=trek_id, is_active=True)
        
        # Validate group size
        if group_size < trek.group_size_min or group_size > trek.group_size_max:
            return Response({
                'error': f'Group size must be between {trek.group_size_min} and {trek.group_size_max}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Find available guide
        available_guides = Guide.objects.filter(
            is_active=True,
            is_verified=True,
            specializations__contains=[trek.region.lower()]  # Simple region matching
        ).order_by('rating')
        
        if not available_guides.exists():
            return Response({
                'error': 'No available guides for this trek'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        guide = available_guides.first()
        
        # Calculate pricing
        base_price = float(trek.price_per_person) * group_size
        eco_discount = 0  # TODO: Calculate based on user's eco points
        final_amount = base_price - eco_discount
        
        # Create booking
        with transaction.atomic():
            booking = Booking.objects.create(
                user=request.user,
                trek=trek,
                guide=guide,
                trek_date=trek_date,
                group_size=group_size,
                total_amount=base_price,
                eco_discount=eco_discount,
                final_amount=final_amount,
                status='pending',
                payment_status='pending',
                special_requests=special_requests
            )
        
        # Return booking details
        serializer = BookingDetailSerializer(booking)
        return Response({
            'message': 'Booking created successfully',
            'booking': serializer.data
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def available_guides(request):
    """Get available guides for a specific trek"""
    trek_id = request.GET.get('trek_id')
    trek_date = request.GET.get('trek_date')
    
    if not trek_id:
        return Response({
            'error': 'trek_id is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        trek = get_object_or_404(Trek, id=trek_id, is_active=True)
        
        # Get available guides
        guides = Guide.objects.filter(
            is_active=True,
            is_verified=True,
            specializations__contains=[trek.region.lower()]
        ).select_related('user').order_by('-rating')
        
        guide_data = []
        for guide in guides:
            guide_data.append({
                'id': guide.id,
                'name': guide.user.get_full_name() or guide.user.username,
                'username': guide.user.username,
                'bio': guide.bio,
                'experience_years': guide.experience_years,
                'rating': guide.rating,
                'total_reviews': guide.total_reviews,
                'languages': guide.languages,
                'specializations': guide.specializations,
                'response_time_hours': guide.response_time_hours
            })
        
        return Response({
            'trek_id': trek_id,
            'guides': guide_data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_booking(request, booking_id):
    """Cancel a booking"""
    try:
        booking = get_object_or_404(Booking, id=booking_id, user=request.user)
        
        if booking.status in ['cancelled', 'completed']:
            return Response({
                'error': 'Cannot cancel this booking'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        booking.status = 'cancelled'
        booking.cancellation_date = timezone.now().date()
        booking.cancellation_reason = request.data.get('reason', 'User requested cancellation')
        
        # Calculate refund (simplified logic)
        if booking.payment_status == 'paid':
            booking.refund_amount = booking.final_amount * 0.8  # 80% refund
            booking.payment_status = 'refunded'
        
        booking.save()
        
        return Response({
            'message': 'Booking cancelled successfully',
            'refund_amount': booking.refund_amount
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def booking_stats(request):
    """API view for booking statistics"""
    user = request.user
    
    # Calculate booking statistics
    bookings = Booking.objects.filter(user=user)
    
    stats = {
        'user_id': user.id,
        'total_bookings': bookings.count(),
        'confirmed_bookings': bookings.filter(status='confirmed').count(),
        'cancelled_bookings': bookings.filter(status='cancelled').count(),
        'completed_bookings': bookings.filter(status='completed').count(),
        'pending_bookings': bookings.filter(status='pending').count(),
    }
    
    return Response(stats, status=status.HTTP_200_OK)