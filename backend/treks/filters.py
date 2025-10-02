import django_filters
from django.db.models import Q
from .models import Trek


class TrekFilter(django_filters.FilterSet):
    """Filter set for Trek model"""
    
    # Text-based filters
    name = django_filters.CharFilter(lookup_expr='icontains')
    location = django_filters.CharFilter(lookup_expr='icontains')
    state = django_filters.CharFilter(lookup_expr='icontains')
    region = django_filters.CharFilter(lookup_expr='icontains')
    
    # Choice-based filters
    difficulty = django_filters.ChoiceFilter(choices=Trek.DIFFICULTY_CHOICES)
    best_season = django_filters.ChoiceFilter(choices=Trek.SEASON_CHOICES)
    
    # Numeric range filters
    price_per_person = django_filters.RangeFilter()
    duration_days = django_filters.RangeFilter()
    altitude = django_filters.RangeFilter()
    group_size_min = django_filters.NumberFilter(lookup_expr='gte')
    group_size_max = django_filters.NumberFilter(lookup_expr='lte')
    
    # Boolean filters
    is_active = django_filters.BooleanFilter()
    
    # Custom filters
    min_rating = django_filters.NumberFilter(method='filter_min_rating')
    max_rating = django_filters.NumberFilter(method='filter_max_rating')
    
    class Meta:
        model = Trek
        fields = [
            'name', 'location', 'state', 'region', 'difficulty', 'best_season',
            'price_per_person', 'duration_days', 'altitude', 'group_size_min',
            'group_size_max', 'is_active', 'min_rating', 'max_rating'
        ]
    
    def filter_min_rating(self, queryset, name, value):
        """Filter treks by minimum average rating"""
        if value:
            return queryset.filter(reviews__rating__gte=value)
        return queryset
    
    def filter_max_rating(self, queryset, name, value):
        """Filter treks by maximum average rating"""
        if value:
            return queryset.filter(reviews__rating__lte=value)
        return queryset
