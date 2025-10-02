from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    Payment, Transaction, Refund, GuidePayout, PaymentMethod, 
    PaymentGateway, CommissionRate
)


@admin.register(PaymentGateway)
class PaymentGatewayAdmin(admin.ModelAdmin):
    list_display = ['name', 'display_name', 'is_active', 'is_test_mode', 'created_at']
    list_filter = ['is_active', 'is_test_mode', 'created_at']
    search_fields = ['name', 'display_name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'user', 'booking_link', 'amount', 'currency', 'status', 
        'payment_method', 'gateway', 'created_at', 'paid_at'
    ]
    list_filter = ['status', 'payment_method', 'gateway', 'currency', 'created_at']
    search_fields = ['id', 'user__username', 'user__email', 'booking__id']
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'paid_at', 'platform_commission',
        'gateway_fee', 'tax_amount', 'net_amount'
    ]
    raw_id_fields = ['user', 'booking', 'gateway']
    
    def booking_link(self, obj):
        if obj.booking:
            url = reverse('admin:bookings_booking_change', args=[obj.booking.id])
            return format_html('<a href="{}">{}</a>', url, f"Booking {obj.booking.id}")
        return "-"
    booking_link.short_description = "Booking"
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'booking', 'gateway')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'payment_link', 'transaction_type', 'amount', 'currency', 
        'status', 'created_at', 'processed_at'
    ]
    list_filter = ['transaction_type', 'status', 'created_at']
    search_fields = ['id', 'payment__id', 'gateway_transaction_id']
    readonly_fields = ['id', 'created_at', 'updated_at', 'processed_at']
    raw_id_fields = ['payment']
    
    def payment_link(self, obj):
        if obj.payment:
            url = reverse('admin:payments_payment_change', args=[obj.payment.id])
            return format_html('<a href="{}">{}</a>', url, f"Payment {str(obj.payment.id)[:8]}")
        return "-"
    payment_link.short_description = "Payment"


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'payment_link', 'amount', 'currency', 'reason', 'status',
        'processed_by', 'is_automatic', 'created_at', 'processed_at'
    ]
    list_filter = ['status', 'reason', 'is_automatic', 'created_at']
    search_fields = ['id', 'payment__id', 'gateway_refund_id']
    readonly_fields = ['id', 'created_at', 'updated_at', 'processed_at']
    raw_id_fields = ['payment', 'processed_by']
    
    def payment_link(self, obj):
        if obj.payment:
            url = reverse('admin:payments_payment_change', args=[obj.payment.id])
            return format_html('<a href="{}">{}</a>', url, f"Payment {str(obj.payment.id)[:8]}")
        return "-"
    payment_link.short_description = "Payment"


@admin.register(GuidePayout)
class GuidePayoutAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'guide', 'payment_link', 'amount', 'currency', 'status',
        'bank_name', 'account_holder_name', 'created_at', 'processed_at'
    ]
    list_filter = ['status', 'created_at']
    search_fields = ['id', 'guide__username', 'guide__email', 'payment__id']
    readonly_fields = ['id', 'created_at', 'updated_at', 'processed_at']
    raw_id_fields = ['guide', 'payment']
    
    def payment_link(self, obj):
        if obj.payment:
            url = reverse('admin:payments_payment_change', args=[obj.payment.id])
            return format_html('<a href="{}">{}</a>', url, f"Payment {str(obj.payment.id)[:8]}")
        return "-"
    payment_link.short_description = "Payment"


@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'user', 'method_type', 'last_four_digits', 'upi_id',
        'wallet_provider', 'is_default', 'is_active', 'created_at'
    ]
    list_filter = ['method_type', 'is_default', 'is_active', 'created_at']
    search_fields = ['id', 'user__username', 'user__email', 'upi_id']
    readonly_fields = ['id', 'created_at', 'updated_at', 'last_used_at']
    raw_id_fields = ['user']


@admin.register(CommissionRate)
class CommissionRateAdmin(admin.ModelAdmin):
    list_display = [
        'booking_type', 'commission_percentage', 'minimum_commission',
        'maximum_commission', 'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['booking_type']
    readonly_fields = ['created_at', 'updated_at']


# Custom admin site configuration
admin.site.site_header = "TrekSherpa Payment Administration"
admin.site.site_title = "TrekSherpa Payments"
admin.site.index_title = "Payment System Management"
