from rest_framework import generics, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Avg, Count
from django.shortcuts import get_object_or_404

from .models import Trek, TrekReview
from .serializers import (
    TrekListSerializer, TrekDetailSerializer, TrekCreateUpdateSerializer,
    TrekReviewSerializer
)
from .filters import TrekFilter


class TrekListView(generics.ListAPIView):
    """API view for listing treks with filtering and search"""
    
    queryset = Trek.objects.filter(is_active=True).select_related().prefetch_related('images', 'reviews')
    serializer_class = TrekListSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = TrekFilter
    search_fields = ['name', 'location', 'state', 'region', 'description']
    ordering_fields = ['name', 'price_per_person', 'altitude', 'duration_days', 'created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter treks based on query parameters"""
        queryset = super().get_queryset()
        
        # Filter by difficulty
        difficulty = self.request.query_params.get('difficulty')
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        
        # Filter by state
        state = self.request.query_params.get('state')
        if state:
            queryset = queryset.filter(state__icontains=state)
        
        # Filter by price range
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        if min_price:
            queryset = queryset.filter(price_per_person__gte=min_price)
        if max_price:
            queryset = queryset.filter(price_per_person__lte=max_price)
        
        # Filter by duration
        min_duration = self.request.query_params.get('min_duration')
        max_duration = self.request.query_params.get('max_duration')
        if min_duration:
            queryset = queryset.filter(duration_days__gte=min_duration)
        if max_duration:
            queryset = queryset.filter(duration_days__lte=max_duration)
        
        # Filter by altitude
        min_altitude = self.request.query_params.get('min_altitude')
        max_altitude = self.request.query_params.get('max_altitude')
        if min_altitude:
            queryset = queryset.filter(altitude__gte=min_altitude)
        if max_altitude:
            queryset = queryset.filter(altitude__lte=max_altitude)
        
        return queryset


class TrekDetailView(generics.RetrieveAPIView):
    """API view for retrieving a single trek"""
    
    queryset = Trek.objects.filter(is_active=True).select_related().prefetch_related(
        'images', 'reviews__reviewer'
    )
    serializer_class = TrekDetailSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    lookup_field = 'id'


class TrekCreateView(generics.CreateAPIView):
    """API view for creating new treks (admin only)"""
    
    queryset = Trek.objects.all()
    serializer_class = TrekCreateUpdateSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        """Set the creator of the trek"""
        serializer.save()


class TrekUpdateView(generics.UpdateAPIView):
    """API view for updating treks (admin only)"""
    
    queryset = Trek.objects.all()
    serializer_class = TrekCreateUpdateSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'id'


class TrekReviewListView(generics.ListCreateAPIView):
    """API view for listing and creating trek reviews"""
    
    serializer_class = TrekReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['rating', 'created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Get reviews for a specific trek"""
        trek_id = self.kwargs.get('trek_id')
        return TrekReview.objects.filter(
            trek_id=trek_id, is_verified=True
        ).select_related('reviewer')
    
    def perform_create(self, serializer):
        """Create review with current user as reviewer"""
        trek_id = self.kwargs.get('trek_id')
        trek = get_object_or_404(Trek, id=trek_id, is_active=True)
        serializer.save(reviewer=self.request.user, trek=trek)


class TrekReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    """API view for retrieving, updating, and deleting trek reviews"""
    
    serializer_class = TrekReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        """Get review for a specific trek"""
        trek_id = self.kwargs.get('trek_id')
        return TrekReview.objects.filter(trek_id=trek_id)
    
    def get_object(self):
        """Get specific review"""
        trek_id = self.kwargs.get('trek_id')
        review_id = self.kwargs.get('pk')
        return get_object_or_404(
            TrekReview,
            id=review_id,
            trek_id=trek_id
        )


@api_view(['GET'])
@permission_classes([IsAuthenticatedOrReadOnly])
def trek_stats(request, trek_id):
    """API view for trek statistics"""
    trek = get_object_or_404(Trek, id=trek_id, is_active=True)
    
    # Calculate statistics
    reviews = trek.reviews.filter(is_verified=True)
    total_reviews = reviews.count()
    
    if total_reviews > 0:
        avg_rating = reviews.aggregate(avg_rating=Avg('rating'))['avg_rating']
        rating_distribution = reviews.values('rating').annotate(count=Count('rating')).order_by('rating')
    else:
        avg_rating = None
        rating_distribution = []
    
    stats = {
        'trek_id': trek.id,
        'trek_name': trek.name,
        'total_reviews': total_reviews,
        'average_rating': round(avg_rating, 1) if avg_rating else None,
        'rating_distribution': list(rating_distribution),
        'total_images': trek.images.count(),
        'is_active': trek.is_active
    }
    
    return Response(stats, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticatedOrReadOnly])
def featured_treks(request):
    """API view for featured treks"""
    # Get treks with highest ratings and most reviews
    featured = Trek.objects.filter(is_active=True).annotate(
        avg_rating=Avg('reviews__rating'),
        total_reviews=Count('reviews')
    ).filter(
        avg_rating__gte=4.0,
        total_reviews__gte=5
    ).order_by('-avg_rating', '-total_reviews')[:6]
    
    serializer = TrekListSerializer(featured, many=True, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticatedOrReadOnly])
def popular_destinations(request):
    """API view for popular trek destinations"""
    # Get states with most active treks
    destinations = Trek.objects.filter(is_active=True).values('state').annotate(
        trek_count=Count('id'),
        avg_price=Avg('price_per_person')
    ).order_by('-trek_count')[:10]
    
    return Response(list(destinations), status=status.HTTP_200_OK)