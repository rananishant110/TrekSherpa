from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Guide, GuideAvailability, GuideReview


@admin.register(Guide)
class GuideAdmin(admin.ModelAdmin):
    """Guide Admin"""
    
    list_display = ['user_name', 'phone', 'experience_years', 'rating', 'total_reviews', 'is_verified', 'verification_status', 'is_active']
    list_filter = ['verification_status', 'is_verified', 'is_active', 'created_at']
    search_fields = ['user__username', 'user__email', 'user__first_name', 'user__last_name', 'phone']
    readonly_fields = ['created_at', 'updated_at', 'rating', 'total_reviews', 'completed_treks']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Guide Information', {
            'fields': ('user', 'bio', 'phone', 'experience_years')
        }),
        ('Skills & Languages', {
            'fields': ('languages', 'specializations', 'certifications')
        }),
        ('Performance Metrics', {
            'fields': ('rating', 'total_reviews', 'completed_treks', 'response_time_hours')
        }),
        ('Verification', {
            'fields': ('is_verified', 'verification_status', 'verification_notes')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def user_name(self, obj):
        """Display user's full name"""
        return f"{obj.user.get_full_name() or obj.user.username}"
    user_name.short_description = 'Guide Name'
    user_name.admin_order_field = 'user__first_name'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')
    
    actions = ['verify_guides', 'unverify_guides', 'activate_guides', 'deactivate_guides']
    
    def verify_guides(self, request, queryset):
        """Action to verify selected guides"""
        updated = queryset.update(verification_status='verified', is_verified=True)
        self.message_user(request, f'{updated} guides have been verified.')
    verify_guides.short_description = "Verify selected guides"
    
    def unverify_guides(self, request, queryset):
        """Action to unverify selected guides"""
        updated = queryset.update(verification_status='rejected', is_verified=False)
        self.message_user(request, f'{updated} guides have been unverified.')
    unverify_guides.short_description = "Unverify selected guides"
    
    def activate_guides(self, request, queryset):
        """Action to activate selected guides"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} guides have been activated.')
    activate_guides.short_description = "Activate selected guides"
    
    def deactivate_guides(self, request, queryset):
        """Action to deactivate selected guides"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} guides have been deactivated.')
    deactivate_guides.short_description = "Deactivate selected guides"


@admin.register(GuideAvailability)
class GuideAvailabilityAdmin(admin.ModelAdmin):
    """Guide Availability Admin"""
    
    list_display = ['guide', 'date', 'is_available', 'max_bookings', 'current_bookings', 'availability_status']
    list_filter = ['is_available', 'date', 'guide__is_active']
    search_fields = ['guide__user__username', 'guide__user__first_name', 'guide__user__last_name']
    date_hierarchy = 'date'
    ordering = ['date']
    
    fieldsets = (
        ('Guide & Date', {
            'fields': ('guide', 'date')
        }),
        ('Availability', {
            'fields': ('is_available', 'max_bookings', 'current_bookings')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
    )
    
    def availability_status(self, obj):
        """Display availability status with color coding"""
        if obj.is_available:
            if obj.current_bookings < obj.max_bookings:
                return format_html('<span style="color: green;">Available ({}/{})</span>', 
                                 obj.current_bookings, obj.max_bookings)
            else:
                return format_html('<span style="color: orange;">Fully Booked</span>')
        else:
            return format_html('<span style="color: red;">Unavailable</span>')
    availability_status.short_description = 'Status'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('guide__user')


@admin.register(GuideReview)
class GuideReviewAdmin(admin.ModelAdmin):
    """Guide Review Admin"""
    
    list_display = ['guide', 'reviewer', 'rating', 'trek_date', 'is_verified', 'created_at']
    list_filter = ['rating', 'is_verified', 'created_at', 'trek_date']
    search_fields = ['guide__user__username', 'reviewer__username', 'title', 'comment']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Review Details', {
            'fields': ('guide', 'reviewer', 'trek_date')
        }),
        ('Rating & Content', {
            'fields': ('rating', 'title', 'comment')
        }),
        ('Verification', {
            'fields': ('is_verified',)
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('guide__user', 'reviewer')
    
    actions = ['verify_reviews', 'unverify_reviews']
    
    def verify_reviews(self, request, queryset):
        """Action to verify selected reviews"""
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} reviews have been verified.')
    verify_reviews.short_description = "Verify selected reviews"
    
    def unverify_reviews(self, request, queryset):
        """Action to unverify selected reviews"""
        updated = queryset.update(is_verified=False)
        self.message_user(request, f'{updated} reviews have been unverified.')
    unverify_reviews.short_description = "Unverify selected reviews"