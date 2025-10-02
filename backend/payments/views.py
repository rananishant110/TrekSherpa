from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q, Sum, Count
from decimal import Decimal
import logging

from .models import Payment, Transaction, Refund, GuidePayout, PaymentMethod, PaymentGateway
from .serializers import (
    PaymentSerializer, PaymentCreateSerializer, TransactionSerializer,
    RefundSerializer, RefundCreateSerializer, GuidePayoutSerializer,
    PaymentMethodSerializer, PaymentMethodCreateSerializer, PaymentSummarySerializer
)
from .services import PaymentService

logger = logging.getLogger(__name__)


class PaymentCreateView(generics.CreateAPIView):
    """Create payment for booking"""
    
    serializer_class = PaymentCreateSerializer
    permission_classes = [IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        """Create payment for booking"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            payment_service = PaymentService()
            payment = payment_service.create_payment(
                user=request.user,
                booking=serializer.validated_data['booking'],
                amount=serializer.validated_data['amount'],
                currency=serializer.validated_data.get('currency', 'INR'),
                payment_method=serializer.validated_data.get('payment_method', 'upi')
            )
            
            # Create UPI payment link
            upi_data = payment_service.create_upi_payment_link(payment)
            
            response_serializer = PaymentSerializer(payment)
            return Response({
                'message': 'Payment created successfully',
                'payment': response_serializer.data,
                'upi_payment': upi_data
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Payment creation failed: {str(e)}")
            return Response({
                'error': 'Payment creation failed',
                'details': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def confirm_upi_payment(request):
    """Confirm UPI payment"""
    try:
        payment_id = request.data.get('payment_id')
        upi_transaction_id = request.data.get('upi_transaction_id')
        
        if not payment_id or not upi_transaction_id:
            return Response({
                'error': 'Payment ID and UPI transaction ID are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        payment_service = PaymentService()
        success = payment_service.verify_upi_payment(payment_id, upi_transaction_id)
        
        if success:
            payment = Payment.objects.get(id=payment_id)
            response_serializer = PaymentSerializer(payment)
            return Response({
                'message': 'Payment confirmed successfully',
                'payment': response_serializer.data
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'error': 'Payment verification failed'
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        logger.error(f"UPI payment confirmation failed: {str(e)}")
        return Response({
            'error': 'Payment confirmation failed',
            'details': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)


class PaymentListView(generics.ListAPIView):
    """List user payments"""
    
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get user payments with optional filtering"""
        queryset = Payment.objects.filter(user=self.request.user)
        
        # Filter by status
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # Filter by payment method
        payment_method = self.request.query_params.get('payment_method')
        if payment_method:
            queryset = queryset.filter(payment_method=payment_method)
        
        return queryset.order_by('-created_at')


class PaymentDetailView(generics.RetrieveAPIView):
    """Get payment details"""
    
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user)


class RefundCreateView(generics.CreateAPIView):
    """Create refund request"""
    
    serializer_class = RefundCreateSerializer
    permission_classes = [IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        """Create refund"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            payment_service = PaymentService()
            refund = payment_service.process_refund(
                payment_id=str(serializer.validated_data['payment'].id),
                amount=serializer.validated_data['amount'],
                reason=serializer.validated_data['reason'],
                processed_by=request.user
            )
            
            response_serializer = RefundSerializer(refund)
            return Response({
                'message': 'Refund processed successfully',
                'refund': response_serializer.data
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Refund processing failed: {str(e)}")
            return Response({
                'error': 'Refund processing failed',
                'details': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


class RefundListView(generics.ListAPIView):
    """List user refunds"""
    
    serializer_class = RefundSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get user refunds"""
        return Refund.objects.filter(
            payment__user=self.request.user
        ).order_by('-created_at')


class TransactionListView(generics.ListAPIView):
    """List user transactions"""
    
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get user transactions"""
        return Transaction.objects.filter(
            payment__user=self.request.user
        ).order_by('-created_at')


class PaymentMethodListView(generics.ListCreateAPIView):
    """List and create payment methods"""
    
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PaymentMethodCreateSerializer
        return PaymentMethodSerializer
    
    def get_queryset(self):
        return PaymentMethod.objects.filter(
            user=self.request.user,
            is_active=True
        ).order_by('-created_at')


class PaymentMethodDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Manage payment method"""
    
    serializer_class = PaymentMethodSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return PaymentMethod.objects.filter(user=self.request.user)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def payment_summary(request):
    """Get user payment summary"""
    try:
        user = request.user
        
        # Get payment statistics
        payments = Payment.objects.filter(user=user)
        
        total_payments = payments.count()
        total_amount = payments.aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
        successful_payments = payments.filter(status='completed').count()
        failed_payments = payments.filter(status='failed').count()
        pending_payments = payments.filter(status__in=['pending', 'processing']).count()
        
        # Get refund statistics
        refunds = Refund.objects.filter(payment__user=user, status='completed')
        total_refunds = refunds.count()
        refund_amount = refunds.aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
        
        # Calculate platform commission
        platform_commission = payments.filter(status='completed').aggregate(
            Sum('platform_commission')
        )['platform_commission__sum'] or Decimal('0')
        
        # Calculate net revenue
        net_revenue = total_amount - refund_amount
        
        summary_data = {
            'total_payments': total_payments,
            'total_amount': total_amount,
            'successful_payments': successful_payments,
            'failed_payments': failed_payments,
            'pending_payments': pending_payments,
            'total_refunds': total_refunds,
            'refund_amount': refund_amount,
            'platform_commission': platform_commission,
            'net_revenue': net_revenue
        }
        
        serializer = PaymentSummarySerializer(summary_data)
        return Response(serializer.data, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Payment summary failed: {str(e)}")
        return Response({
            'error': 'Failed to get payment summary',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def payment_status(request, payment_id):
    """Get payment status"""
    try:
        payment = get_object_or_404(Payment, id=payment_id, user=request.user)
        
        return Response({
            'payment_id': str(payment.id),
            'status': payment.status,
            'amount': payment.amount,
            'currency': payment.currency,
            'payment_method': payment.payment_method,
            'created_at': payment.created_at,
            'paid_at': payment.paid_at
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Payment status check failed: {str(e)}")
        return Response({
            'error': 'Failed to get payment status',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def available_payment_methods(request):
    """Get available payment methods (UPI focused)"""
    try:
        payment_methods = [
            {
                'type': 'upi',
                'name': 'UPI',
                'description': 'Pay using UPI ID or QR code',
                'icon': 'upi',
                'is_primary': True
            },
            {
                'type': 'card',
                'name': 'Credit/Debit Card',
                'description': 'Pay using your card',
                'icon': 'card',
                'is_primary': False
            },
            {
                'type': 'netbanking',
                'name': 'Net Banking',
                'description': 'Pay using your bank account',
                'icon': 'bank',
                'is_primary': False
            }
        ]
        
        return Response({
            'payment_methods': payment_methods
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Available payment methods failed: {str(e)}")
        return Response({
            'error': 'Failed to get payment methods',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# Guide payout views (for guides)
class GuidePayoutListView(generics.ListAPIView):
    """List guide payouts"""
    
    serializer_class = GuidePayoutSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get guide payouts"""
        return GuidePayout.objects.filter(
            guide=self.request.user
        ).order_by('-created_at')


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def guide_earnings(request):
    """Get guide earnings summary"""
    try:
        guide = request.user
        
        # Get payout statistics
        payouts = GuidePayout.objects.filter(guide=guide)
        
        total_payouts = payouts.count()
        total_earnings = payouts.filter(status='completed').aggregate(
            Sum('amount')
        )['amount__sum'] or Decimal('0')
        pending_payouts = payouts.filter(status='pending').count()
        completed_payouts = payouts.filter(status='completed').count()
        
        # Get recent payouts
        recent_payouts = payouts.filter(status='completed')[:5]
        
        return Response({
            'total_payouts': total_payouts,
            'total_earnings': total_earnings,
            'pending_payouts': pending_payouts,
            'completed_payouts': completed_payouts,
            'recent_payouts': GuidePayoutSerializer(recent_payouts, many=True).data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Guide earnings failed: {str(e)}")
        return Response({
            'error': 'Failed to get guide earnings',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)