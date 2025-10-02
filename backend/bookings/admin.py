from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Booking, BookingParticipant, BookingMessage


class BookingParticipantInline(admin.TabularInline):
    """Inline admin for booking participants"""
    model = BookingParticipant
    extra = 1
    fields = ['name', 'age', 'phone', 'email', 'emergency_contact_name', 'emergency_contact_phone']


class BookingMessageInline(admin.TabularInline):
    """Inline admin for booking messages"""
    model = BookingMessage
    extra = 0
    fields = ['sender', 'message', 'is_read', 'created_at']
    readonly_fields = ['created_at']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('sender')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """Booking Admin"""
    
    list_display = ['booking_id', 'user', 'trek', 'guide', 'trek_date', 'group_size', 'status', 'payment_status', 'total_amount', 'created_at']
    list_filter = ['status', 'payment_status', 'trek_date', 'created_at', 'trek__difficulty']
    search_fields = ['booking_id', 'user__username', 'user__email', 'trek__name', 'guide__user__username']
    readonly_fields = ['booking_id', 'created_at', 'updated_at', 'payment_date']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Booking Information', {
            'fields': ('booking_id', 'user', 'trek', 'guide')
        }),
        ('Trek Details', {
            'fields': ('booking_date', 'trek_date', 'group_size')
        }),
        ('Pricing', {
            'fields': ('total_amount', 'eco_discount', 'final_amount')
        }),
        ('Status', {
            'fields': ('status', 'payment_status')
        }),
        ('Payment Information', {
            'fields': ('payment_id', 'payment_method', 'payment_date')
        }),
        ('Additional Information', {
            'fields': ('special_requests', 'emergency_contacts')
        }),
        ('Cancellation', {
            'fields': ('cancellation_reason', 'cancellation_date', 'refund_amount')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    inlines = [BookingParticipantInline, BookingMessageInline]
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'trek', 'guide__user')
    
    actions = ['confirm_bookings', 'cancel_bookings', 'mark_paid', 'process_refunds']
    
    def confirm_bookings(self, request, queryset):
        """Action to confirm selected bookings"""
        updated = queryset.update(status='confirmed')
        self.message_user(request, f'{updated} bookings have been confirmed.')
    confirm_bookings.short_description = "Confirm selected bookings"
    
    def cancel_bookings(self, request, queryset):
        """Action to cancel selected bookings"""
        updated = queryset.update(status='cancelled')
        self.message_user(request, f'{updated} bookings have been cancelled.')
    cancel_bookings.short_description = "Cancel selected bookings"
    
    def mark_paid(self, request, queryset):
        """Action to mark bookings as paid"""
        updated = queryset.update(payment_status='paid')
        self.message_user(request, f'{updated} bookings have been marked as paid.')
    mark_paid.short_description = "Mark as paid"
    
    def process_refunds(self, request, queryset):
        """Action to process refunds for cancelled bookings"""
        cancelled_bookings = queryset.filter(status='cancelled', payment_status='paid')
        updated = cancelled_bookings.update(payment_status='refunded')
        self.message_user(request, f'{updated} refunds have been processed.')
    process_refunds.short_description = "Process refunds"


@admin.register(BookingParticipant)
class BookingParticipantAdmin(admin.ModelAdmin):
    """Booking Participant Admin"""
    
    list_display = ['name', 'booking', 'age', 'phone', 'email']
    list_filter = ['age', 'booking__status']
    search_fields = ['name', 'phone', 'email', 'booking__booking_id']
    ordering = ['booking', 'name']
    
    fieldsets = (
        ('Participant Information', {
            'fields': ('booking', 'name', 'age', 'phone', 'email')
        }),
        ('Emergency Contact', {
            'fields': ('emergency_contact_name', 'emergency_contact_phone')
        }),
        ('Special Requirements', {
            'fields': ('medical_conditions', 'dietary_restrictions')
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('booking__trek', 'booking__user')


@admin.register(BookingMessage)
class BookingMessageAdmin(admin.ModelAdmin):
    """Booking Message Admin"""
    
    list_display = ['booking', 'sender', 'message_preview', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['booking__booking_id', 'sender__username', 'message']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Message Details', {
            'fields': ('booking', 'sender', 'message')
        }),
        ('Status', {
            'fields': ('is_read',)
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
    
    def message_preview(self, obj):
        """Display message preview"""
        if len(obj.message) > 50:
            return obj.message[:50] + "..."
        return obj.message
    message_preview.short_description = 'Message Preview'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('booking', 'sender')
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        """Action to mark messages as read"""
        updated = queryset.update(is_read=True)
        self.message_user(request, f'{updated} messages have been marked as read.')
    mark_as_read.short_description = "Mark as read"
    
    def mark_as_unread(self, request, queryset):
        """Action to mark messages as unread"""
        updated = queryset.update(is_read=False)
        self.message_user(request, f'{updated} messages have been marked as unread.')
    mark_as_unread.short_description = "Mark as unread"