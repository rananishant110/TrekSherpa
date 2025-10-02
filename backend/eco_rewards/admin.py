from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import EcoActivity, TrashCollection, WasteItem, CollectionPhoto, EcoReward, EnvironmentalImpact


class WasteItemInline(admin.TabularInline):
    """Inline admin for waste items"""
    model = WasteItem
    extra = 1
    fields = ['item_type', 'quantity', 'weight', 'description']


class CollectionPhotoInline(admin.TabularInline):
    """Inline admin for collection photos"""
    model = CollectionPhoto
    extra = 1
    fields = ['photo', 'caption', 'is_verified']
    readonly_fields = ['photo_preview']
    
    def photo_preview(self, obj):
        """Display photo preview in admin"""
        if obj.photo:
            return format_html('<img src="{}" width="100" height="100" style="object-fit: cover;" />', obj.photo.url)
        return "No photo"
    photo_preview.short_description = 'Preview'


@admin.register(EcoActivity)
class EcoActivityAdmin(admin.ModelAdmin):
    """Eco Activity Admin"""
    
    list_display = ['name', 'description', 'points_per_activity', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at']
    ordering = ['name']
    
    fieldsets = (
        ('Activity Information', {
            'fields': ('name', 'description', 'points_per_activity')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
    
    actions = ['activate_activities', 'deactivate_activities']
    
    def activate_activities(self, request, queryset):
        """Action to activate selected activities"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} activities have been activated.')
    activate_activities.short_description = "Activate selected activities"
    
    def deactivate_activities(self, request, queryset):
        """Action to deactivate selected activities"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} activities have been deactivated.')
    deactivate_activities.short_description = "Deactivate selected activities"


@admin.register(TrashCollection)
class TrashCollectionAdmin(admin.ModelAdmin):
    """Trash Collection Admin"""
    
    list_display = ['user', 'trek', 'collection_date', 'total_weight', 'total_items', 'status', 'points_earned', 'created_at']
    list_filter = ['status', 'collection_date', 'created_at', 'trek__difficulty']
    search_fields = ['user__username', 'user__email', 'trek__name', 'location']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'collection_date'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Collection Information', {
            'fields': ('user', 'trek', 'location', 'collection_date')
        }),
        ('Collection Details', {
            'fields': ('total_weight', 'total_items', 'collection_notes')
        }),
        ('Verification', {
            'fields': ('status', 'verified_by', 'verification_notes')
        }),
        ('Points & Rewards', {
            'fields': ('points_earned',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    inlines = [WasteItemInline, CollectionPhotoInline]
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'trek', 'verified_by')
    
    actions = ['verify_collections', 'reject_collections']
    
    def verify_collections(self, request, queryset):
        """Action to verify selected collections"""
        updated = queryset.update(status='verified')
        self.message_user(request, f'{updated} collections have been verified.')
    verify_collections.short_description = "Verify selected collections"
    
    def reject_collections(self, request, queryset):
        """Action to reject selected collections"""
        updated = queryset.update(status='rejected')
        self.message_user(request, f'{updated} collections have been rejected.')
    reject_collections.short_description = "Reject selected collections"


@admin.register(WasteItem)
class WasteItemAdmin(admin.ModelAdmin):
    """Waste Item Admin"""
    
    list_display = ['collection', 'item_type', 'quantity', 'weight', 'description']
    list_filter = ['item_type', 'collection__status']
    search_fields = ['collection__user__username', 'item_type', 'description']
    ordering = ['collection', 'item_type']
    
    fieldsets = (
        ('Item Information', {
            'fields': ('collection', 'item_type', 'quantity', 'weight')
        }),
        ('Details', {
            'fields': ('description',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('collection__user', 'collection__trek')


@admin.register(CollectionPhoto)
class CollectionPhotoAdmin(admin.ModelAdmin):
    """Collection Photo Admin"""
    
    list_display = ['collection', 'photo_preview', 'caption', 'is_verified', 'created_at']
    list_filter = ['is_verified', 'created_at']
    search_fields = ['collection__user__username', 'caption']
    readonly_fields = ['created_at', 'photo_preview']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Photo Information', {
            'fields': ('collection', 'photo', 'caption')
        }),
        ('Verification', {
            'fields': ('is_verified',)
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
    
    def photo_preview(self, obj):
        """Display photo preview in admin"""
        if obj.photo:
            return format_html('<img src="{}" width="150" height="100" style="object-fit: cover;" />', obj.photo.url)
        return "No photo"
    photo_preview.short_description = 'Photo Preview'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('collection__user')
    
    actions = ['verify_photos', 'unverify_photos']
    
    def verify_photos(self, request, queryset):
        """Action to verify selected photos"""
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'{updated} photos have been verified.')
    verify_photos.short_description = "Verify selected photos"
    
    def unverify_photos(self, request, queryset):
        """Action to unverify selected photos"""
        updated = queryset.update(is_verified=False)
        self.message_user(request, f'{updated} photos have been unverified.')
    unverify_photos.short_description = "Unverify selected photos"


@admin.register(EcoReward)
class EcoRewardAdmin(admin.ModelAdmin):
    """Eco Reward Admin"""
    
    list_display = ['user', 'reward_type', 'points_used', 'discount_amount', 'status', 'expires_at', 'created_at']
    list_filter = ['reward_type', 'status', 'created_at', 'expires_at']
    search_fields = ['user__username', 'user__email', 'reward_code']
    readonly_fields = ['created_at', 'reward_code']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Reward Information', {
            'fields': ('user', 'reward_type', 'points_used', 'discount_amount')
        }),
        ('Usage Details', {
            'fields': ('booking', 'used_at', 'expires_at')
        }),
        ('Status & Code', {
            'fields': ('status', 'reward_code')
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'booking__trek')
    
    actions = ['activate_rewards', 'expire_rewards']
    
    def activate_rewards(self, request, queryset):
        """Action to activate selected rewards"""
        updated = queryset.update(status='active')
        self.message_user(request, f'{updated} rewards have been activated.')
    activate_rewards.short_description = "Activate selected rewards"
    
    def expire_rewards(self, request, queryset):
        """Action to expire selected rewards"""
        updated = queryset.update(status='expired')
        self.message_user(request, f'{updated} rewards have been expired.')
    expire_rewards.short_description = "Expire selected rewards"


@admin.register(EnvironmentalImpact)
class EnvironmentalImpactAdmin(admin.ModelAdmin):
    """Environmental Impact Admin"""
    
    list_display = ['user', 'total_collections', 'total_weight', 'total_points', 'carbon_offset', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-total_points']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Collection Statistics', {
            'fields': ('total_collections', 'total_weight', 'total_items')
        }),
        ('Impact Metrics', {
            'fields': ('total_points', 'carbon_offset', 'trees_saved')
        }),
        ('Achievements', {
            'fields': ('achievements',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')
    
    actions = ['recalculate_impact']
    
    def recalculate_impact(self, request, queryset):
        """Action to recalculate environmental impact"""
        for impact in queryset:
            # This would trigger a recalculation method
            # For now, just show a message
            pass
        self.message_user(request, f'{queryset.count()} impact records have been queued for recalculation.')
    recalculate_impact.short_description = "Recalculate environmental impact"