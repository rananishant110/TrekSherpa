from rest_framework import generics, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Avg, Count
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import Guide, GuideAvailability, GuideReview
from .serializers import (
    GuideListSerializer, GuideDetailSerializer, GuideCreateUpdateSerializer,
    GuideAvailabilityCreateUpdateSerializer, GuideReviewSerializer
)
from .filters import GuideFilter


class GuideListView(generics.ListAPIView):
    """API view for listing guides with filtering and search"""
    
    queryset = Guide.objects.filter(is_active=True, is_verified=True).select_related('user').prefetch_related('reviews')
    serializer_class = GuideListSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = GuideFilter
    search_fields = ['user__first_name', 'user__last_name', 'user__username', 'bio', 'specializations']
    ordering_fields = ['rating', 'experience_years', 'total_reviews', 'created_at']
    ordering = ['-rating', '-total_reviews']
    
    def get_queryset(self):
        """Filter guides based on query parameters"""
        queryset = super().get_queryset()
        
        # Filter by experience years
        min_experience = self.request.query_params.get('min_experience')
        max_experience = self.request.query_params.get('max_experience')
        if min_experience:
            queryset = queryset.filter(experience_years__gte=min_experience)
        if max_experience:
            queryset = queryset.filter(experience_years__lte=max_experience)
        
        # Filter by rating
        min_rating = self.request.query_params.get('min_rating')
        if min_rating:
            queryset = queryset.filter(rating__gte=min_rating)
        
        # Filter by languages
        languages = self.request.query_params.get('languages')
        if languages:
            language_list = [lang.strip() for lang in languages.split(',')]
            queryset = queryset.filter(languages__overlap=language_list)
        
        # Filter by specializations
        specializations = self.request.query_params.get('specializations')
        if specializations:
            spec_list = [spec.strip() for spec in specializations.split(',')]
            queryset = queryset.filter(specializations__overlap=spec_list)
        
        return queryset


class GuideDetailView(generics.RetrieveAPIView):
    """API view for retrieving a single guide"""
    
    queryset = Guide.objects.filter(is_active=True, is_verified=True).select_related('user').prefetch_related(
        'reviews__reviewer', 'availability'
    )
    serializer_class = GuideDetailSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    lookup_field = 'id'


class GuideCreateView(generics.CreateAPIView):
    """API view for creating new guide profiles"""
    
    queryset = Guide.objects.all()
    serializer_class = GuideCreateUpdateSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        """Set the user as the guide"""
        serializer.save(user=self.request.user)


class GuideUpdateView(generics.UpdateAPIView):
    """API view for updating guide profiles"""
    
    serializer_class = GuideCreateUpdateSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get guides for the current user"""
        return Guide.objects.filter(user=self.request.user)


class GuideAvailabilityListView(generics.ListCreateAPIView):
    """API view for listing and creating guide availability"""
    
    serializer_class = GuideAvailabilityCreateUpdateSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['date']
    ordering = ['date']
    
    def get_queryset(self):
        """Get availability for a specific guide"""
        guide_id = self.kwargs.get('guide_id')
        guide = get_object_or_404(Guide, id=guide_id)
        
        # Only allow guide to manage their own availability
        if guide.user != self.request.user:
            return GuideAvailability.objects.none()
        
        return GuideAvailability.objects.filter(guide=guide)
    
    def perform_create(self, serializer):
        """Create availability for the guide"""
        guide_id = self.kwargs.get('guide_id')
        guide = get_object_or_404(Guide, id=guide_id, user=self.request.user)
        serializer.save(guide=guide)


class GuideAvailabilityDetailView(generics.RetrieveUpdateDestroyAPIView):
    """API view for retrieving, updating, and deleting guide availability"""
    
    serializer_class = GuideAvailabilityCreateUpdateSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get availability for a specific guide"""
        guide_id = self.kwargs.get('guide_id')
        guide = get_object_or_404(Guide, id=guide_id)
        
        # Only allow guide to manage their own availability
        if guide.user != self.request.user:
            return GuideAvailability.objects.none()
        
        return GuideAvailability.objects.filter(guide=guide)
    
    def get_object(self):
        """Get specific availability"""
        guide_id = self.kwargs.get('guide_id')
        availability_id = self.kwargs.get('pk')
        return get_object_or_404(
            GuideAvailability,
            id=availability_id,
            guide_id=guide_id,
            guide__user=self.request.user
        )


class GuideReviewListView(generics.ListCreateAPIView):
    """API view for listing and creating guide reviews"""
    
    serializer_class = GuideReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['rating', 'created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Get reviews for a specific guide"""
        guide_id = self.kwargs.get('guide_id')
        return GuideReview.objects.filter(
            guide_id=guide_id, is_verified=True
        ).select_related('reviewer')
    
    def perform_create(self, serializer):
        """Create review with current user as reviewer"""
        guide_id = self.kwargs.get('guide_id')
        guide = get_object_or_404(Guide, id=guide_id, is_active=True, is_verified=True)
        serializer.save(reviewer=self.request.user, guide=guide)


class GuideReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    """API view for retrieving, updating, and deleting guide reviews"""
    
    serializer_class = GuideReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        """Get review for a specific guide"""
        guide_id = self.kwargs.get('guide_id')
        return GuideReview.objects.filter(guide_id=guide_id)
    
    def get_object(self):
        """Get specific review"""
        guide_id = self.kwargs.get('guide_id')
        review_id = self.kwargs.get('pk')
        return get_object_or_404(
            GuideReview,
            id=review_id,
            guide_id=guide_id
        )


@api_view(['GET'])
@permission_classes([IsAuthenticatedOrReadOnly])
def guide_stats(request, guide_id):
    """API view for guide statistics"""
    guide = get_object_or_404(Guide, id=guide_id, is_active=True, is_verified=True)
    
    # Calculate statistics
    reviews = guide.reviews.filter(is_verified=True)
    total_reviews = reviews.count()
    
    if total_reviews > 0:
        avg_rating = reviews.aggregate(avg_rating=Avg('rating'))['avg_rating']
        rating_distribution = reviews.values('rating').annotate(count=Count('rating')).order_by('rating')
    else:
        avg_rating = None
        rating_distribution = []
    
    # Get availability stats
    today = timezone.now().date()
    upcoming_availability = guide.availability.filter(
        date__gte=today, is_available=True
    ).count()
    
    stats = {
        'guide_id': guide.id,
        'guide_name': guide.user.get_full_name(),
        'total_reviews': total_reviews,
        'average_rating': round(avg_rating, 1) if avg_rating else None,
        'rating_distribution': list(rating_distribution),
        'completed_treks': guide.completed_treks,
        'upcoming_availability': upcoming_availability,
        'response_time_hours': guide.response_time_hours,
        'is_verified': guide.is_verified,
        'is_active': guide.is_active
    }
    
    return Response(stats, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticatedOrReadOnly])
def top_guides(request):
    """API view for top-rated guides"""
    # Get guides with highest ratings and most reviews
    top_guides = Guide.objects.filter(
        is_active=True, is_verified=True
    ).annotate(
        total_reviews=Count('reviews')
    ).filter(
        rating__gte=4.5,
        total_reviews__gte=10
    ).order_by('-rating', '-total_reviews')[:10]
    
    serializer = GuideListSerializer(top_guides, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_guide_profile(request):
    """API view for current user's guide profile"""
    try:
        guide = Guide.objects.get(user=request.user)
        serializer = GuideDetailSerializer(guide)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Guide.DoesNotExist:
        return Response(
            {'error': 'Guide profile not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )