import django_filters
from django.db.models import Q
from .models import Guide


class GuideFilter(django_filters.FilterSet):
    """Filter set for Guide model"""
    
    # Text-based filters
    bio = django_filters.CharFilter(lookup_expr='icontains')
    
    # Choice-based filters
    verification_status = django_filters.ChoiceFilter(choices=[
        ('pending', 'Pending'),
        ('under_review', 'Under Review'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ])
    
    # Numeric range filters
    experience_years = django_filters.RangeFilter()
    rating = django_filters.RangeFilter()
    total_reviews = django_filters.RangeFilter()
    response_time_hours = django_filters.RangeFilter()
    
    # Boolean filters
    is_verified = django_filters.BooleanFilter()
    is_active = django_filters.BooleanFilter()
    
    # Array field filters
    languages = django_filters.CharFilter(method='filter_languages')
    specializations = django_filters.CharFilter(method='filter_specializations')
    
    class Meta:
        model = Guide
        fields = [
            'bio', 'verification_status', 'experience_years', 'rating',
            'total_reviews', 'response_time_hours', 'is_verified', 'is_active',
            'languages', 'specializations'
        ]
    
    def filter_languages(self, queryset, name, value):
        """Filter guides by languages"""
        if value:
            language_list = [lang.strip() for lang in value.split(',')]
            return queryset.filter(languages__overlap=language_list)
        return queryset
    
    def filter_specializations(self, queryset, name, value):
        """Filter guides by specializations"""
        if value:
            spec_list = [spec.strip() for spec in value.split(',')]
            return queryset.filter(specializations__overlap=spec_list)
        return queryset
