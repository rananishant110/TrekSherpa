from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    Payment, Transaction, Refund, GuidePayout, PaymentMethod, 
    PaymentGateway, CommissionRate
)

User = get_user_model()


class PaymentGatewaySerializer(serializers.ModelSerializer):
    """Serializer for payment gateways"""
    
    class Meta:
        model = PaymentGateway
        fields = [
            'id', 'name', 'display_name', 'is_active', 'is_test_mode',
            'supported_currencies', 'supported_payment_methods', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class PaymentSerializer(serializers.ModelSerializer):
    """Serializer for payments"""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    booking_title = serializers.CharField(source='booking.trek.title', read_only=True)
    gateway_name = serializers.CharField(source='gateway.display_name', read_only=True)
    
    class Meta:
        model = Payment
        fields = [
            'id', 'user', 'user_name', 'user_email', 'booking', 'booking_title',
            'gateway', 'gateway_name', 'amount', 'currency', 'payment_method',
            'status', 'gateway_payment_id', 'platform_commission', 'gateway_fee',
            'tax_amount', 'net_amount', 'created_at', 'updated_at', 'paid_at',
            'expires_at'
        ]
        read_only_fields = [
            'id', 'platform_commission', 'gateway_fee', 'tax_amount', 'net_amount',
            'created_at', 'updated_at', 'paid_at'
        ]


class PaymentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating payments"""
    
    class Meta:
        model = Payment
        fields = [
            'booking', 'amount', 'currency', 'payment_method'
        ]
    
    def validate_amount(self, value):
        """Validate payment amount"""
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero")
        return value
    
    def validate_booking(self, value):
        """Validate booking exists and belongs to user"""
        if not value:
            raise serializers.ValidationError("Booking is required")
        return value


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer for transactions"""
    
    payment_amount = serializers.DecimalField(source='payment.amount', max_digits=10, decimal_places=2, read_only=True)
    payment_currency = serializers.CharField(source='payment.currency', read_only=True)
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'payment', 'payment_amount', 'payment_currency', 'transaction_type',
            'amount', 'currency', 'status', 'gateway_transaction_id', 'description',
            'reference_id', 'created_at', 'updated_at', 'processed_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'processed_at']


class RefundSerializer(serializers.ModelSerializer):
    """Serializer for refunds"""
    
    payment_amount = serializers.DecimalField(source='payment.amount', max_digits=10, decimal_places=2, read_only=True)
    payment_currency = serializers.CharField(source='payment.currency', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)
    
    class Meta:
        model = Refund
        fields = [
            'id', 'payment', 'payment_amount', 'payment_currency', 'amount',
            'currency', 'reason', 'reason_description', 'status',
            'gateway_refund_id', 'processed_by', 'processed_by_name',
            'is_automatic', 'created_at', 'updated_at', 'processed_at'
        ]
        read_only_fields = [
            'id', 'gateway_refund_id', 'processed_by', 'is_automatic',
            'created_at', 'updated_at', 'processed_at'
        ]


class RefundCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating refunds"""
    
    class Meta:
        model = Refund
        fields = ['payment', 'amount', 'reason', 'reason_description']
    
    def validate_amount(self, value):
        """Validate refund amount"""
        if value <= 0:
            raise serializers.ValidationError("Refund amount must be greater than zero")
        return value
    
    def validate(self, attrs):
        """Validate refund against payment"""
        payment = attrs.get('payment')
        amount = attrs.get('amount')
        
        if payment and amount:
            # Check if payment can be refunded
            if not payment.can_be_refunded():
                raise serializers.ValidationError("Payment cannot be refunded")
            
            # Check if refund amount is valid
            total_refunded = sum(refund.amount for refund in payment.refunds.filter(status='completed'))
            max_refundable = payment.amount - total_refunded
            
            if amount > max_refundable:
                raise serializers.ValidationError(f"Refund amount cannot exceed {max_refundable}")
        
        return attrs


class GuidePayoutSerializer(serializers.ModelSerializer):
    """Serializer for guide payouts"""
    
    guide_name = serializers.CharField(source='guide.get_full_name', read_only=True)
    guide_email = serializers.CharField(source='guide.email', read_only=True)
    payment_amount = serializers.DecimalField(source='payment.amount', max_digits=10, decimal_places=2, read_only=True)
    
    class Meta:
        model = GuidePayout
        fields = [
            'id', 'guide', 'guide_name', 'guide_email', 'payment', 'payment_amount',
            'amount', 'currency', 'status', 'bank_account_number', 'bank_ifsc',
            'bank_name', 'account_holder_name', 'gateway_payout_id', 'created_at',
            'updated_at', 'processed_at'
        ]
        read_only_fields = [
            'id', 'gateway_payout_id', 'created_at', 'updated_at', 'processed_at'
        ]


class PaymentMethodSerializer(serializers.ModelSerializer):
    """Serializer for payment methods"""
    
    class Meta:
        model = PaymentMethod
        fields = [
            'id', 'method_type', 'last_four_digits', 'expiry_month', 'expiry_year',
            'upi_id', 'wallet_provider', 'wallet_id', 'is_default', 'is_active',
            'created_at', 'updated_at', 'last_used_at'
        ]
        read_only_fields = [
            'id', 'encrypted_data', 'created_at', 'updated_at', 'last_used_at'
        ]


class PaymentMethodCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating payment methods"""
    
    class Meta:
        model = PaymentMethod
        fields = [
            'method_type', 'last_four_digits', 'expiry_month', 'expiry_year',
            'upi_id', 'wallet_provider', 'wallet_id', 'is_default'
        ]
    
    def validate(self, attrs):
        """Validate payment method data"""
        method_type = attrs.get('method_type')
        
        if method_type == 'card':
            if not attrs.get('last_four_digits'):
                raise serializers.ValidationError("Last four digits required for card")
            if not attrs.get('expiry_month') or not attrs.get('expiry_year'):
                raise serializers.ValidationError("Expiry date required for card")
        
        elif method_type == 'upi':
            if not attrs.get('upi_id'):
                raise serializers.ValidationError("UPI ID required for UPI payment method")
        
        elif method_type == 'wallet':
            if not attrs.get('wallet_provider') or not attrs.get('wallet_id'):
                raise serializers.ValidationError("Wallet provider and ID required for wallet payment method")
        
        return attrs


class CommissionRateSerializer(serializers.ModelSerializer):
    """Serializer for commission rates"""
    
    class Meta:
        model = CommissionRate
        fields = [
            'id', 'booking_type', 'commission_percentage', 'minimum_commission',
            'maximum_commission', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PaymentSummarySerializer(serializers.Serializer):
    """Serializer for payment summary"""
    
    total_payments = serializers.IntegerField()
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    successful_payments = serializers.IntegerField()
    failed_payments = serializers.IntegerField()
    pending_payments = serializers.IntegerField()
    total_refunds = serializers.IntegerField()
    refund_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    platform_commission = serializers.DecimalField(max_digits=10, decimal_places=2)
    net_revenue = serializers.DecimalField(max_digits=10, decimal_places=2)


class PaymentIntentSerializer(serializers.Serializer):
    """Serializer for payment intent creation"""
    
    booking_id = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    currency = serializers.CharField(max_length=3, default='INR')
    payment_method = serializers.CharField(max_length=20)
    gateway = serializers.CharField(max_length=50)
    
    def validate_amount(self, value):
        """Validate payment amount"""
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero")
        return value


class PaymentConfirmationSerializer(serializers.Serializer):
    """Serializer for payment confirmation"""
    
    payment_id = serializers.UUIDField()
    gateway_payment_id = serializers.CharField()
    gateway_response = serializers.JSONField()
    
    def validate_payment_id(self, value):
        """Validate payment exists"""
        try:
            Payment.objects.get(id=value)
        except Payment.DoesNotExist:
            raise serializers.ValidationError("Payment not found")
        return value
