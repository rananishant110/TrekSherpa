from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import Trek, TrekImage, TrekReview


class TrekImageInline(admin.TabularInline):
    """Inline admin for trek images"""
    model = TrekImage
    extra = 1
    fields = ['image', 'caption', 'is_primary', 'order']
    readonly_fields = ['image_preview']
    
    def image_preview(self, obj):
        """Display image preview in admin"""
        if obj.image:
            return format_html('<img src="{}" width="100" height="100" style="object-fit: cover;" />', obj.image.url)
        return "No image"
    image_preview.short_description = 'Preview'


@admin.register(Trek)
class TrekAdmin(admin.ModelAdmin):
    """Trek Admin"""
    
    list_display = ['name', 'location', 'state', 'difficulty', 'duration_days', 'altitude', 'price_per_person', 'is_active', 'created_at']
    list_filter = ['difficulty', 'best_season', 'is_active', 'state', 'created_at']
    search_fields = ['name', 'location', 'state', 'region', 'description']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'location', 'state', 'region', 'is_active')
        }),
        ('Location Details', {
            'fields': ('latitude', 'longitude', 'altitude')
        }),
        ('Trek Details', {
            'fields': ('difficulty', 'duration_days', 'best_season', 'price_per_person')
        }),
        ('Group Information', {
            'fields': ('group_size_min', 'group_size_max')
        }),
        ('Content', {
            'fields': ('description', 'highlights', 'itinerary', 'required_gear', 'safety_guidelines')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    inlines = [TrekImageInline]
    
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('images')
    
    actions = ['activate_treks', 'deactivate_treks', 'duplicate_treks']
    
    def activate_treks(self, request, queryset):
        """Action to activate selected treks"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} treks have been activated.')
    activate_treks.short_description = "Activate selected treks"
    
    def deactivate_treks(self, request, queryset):
        """Action to deactivate selected treks"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} treks have been deactivated.')
    deactivate_treks.short_description = "Deactivate selected treks"
    
    def duplicate_treks(self, request, queryset):
        """Action to duplicate selected treks"""
        duplicated_count = 0
        for trek in queryset:
            trek.pk = None
            trek.name = f"{trek.name} (Copy)"
            trek.save()
            duplicated_count += 1
        self.message_user(request, f'{duplicated_count} treks have been duplicated.')
    duplicate_treks.short_description = "Duplicate selected treks"


@admin.register(TrekImage)
class TrekImageAdmin(admin.ModelAdmin):
    """Trek Image Admin"""
    
    list_display = ['trek', 'image_preview', 'caption', 'is_primary', 'order']
    list_filter = ['is_primary', 'trek__is_active']
    search_fields = ['trek__name', 'caption']
    ordering = ['trek', 'order']
    
    def image_preview(self, obj):
        """Display image preview in admin"""
        if obj.image:
            return format_html('<img src="{}" width="150" height="100" style="object-fit: cover;" />', obj.image.url)
        return "No image"
    image_preview.short_description = 'Preview'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('trek')


@admin.register(TrekReview)
class TrekReviewAdmin(admin.ModelAdmin):
    """Trek Review Admin"""
    
    list_display = ['trek', 'reviewer', 'rating', 'trek_date', 'is_verified', 'created_at']
    list_filter = ['rating', 'is_verified', 'created_at', 'trek_date']
    search_fields = ['trek__name', 'reviewer__username', 'title', 'comment']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Review Details', {
            'fields': ('trek', 'reviewer', 'trek_date')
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
        return super().get_queryset(request).select_related('trek', 'reviewer')
    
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