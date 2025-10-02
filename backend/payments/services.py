from django.conf import settings
from django.utils import timezone
from decimal import Decimal
import logging
from typing import Dict, Any, Optional
from .models import Payment, PaymentGateway, Transaction, Refund, GuidePayout, CommissionRate

logger = logging.getLogger(__name__)


class PaymentService:
    """Simplified payment service focused on UPI and basic payment processing"""
    
    def create_payment(self, user, booking, amount: Decimal, currency: str = 'INR', 
                      payment_method: str = 'upi') -> Payment:
        """Create a new payment"""
        try:
            # Get or create default payment gateway
            gateway, created = PaymentGateway.objects.get_or_create(
                name='upi',
                defaults={
                    'display_name': 'UPI Payment',
                    'is_active': True,
                    'is_test_mode': True,
                    'supported_currencies': ['INR'],
                    'supported_payment_methods': ['upi', 'card', 'netbanking'],
                    'config': {}
                }
            )
            
            # Create payment record
            payment = Payment.objects.create(
                user=user,
                booking=booking,
                gateway=gateway,
                amount=amount,
                currency=currency,
                payment_method=payment_method,
                status='pending'
            )
            
            # Calculate commission
            payment.calculate_commission()
            payment.save()
            
            # Create transaction record
            Transaction.objects.create(
                payment=payment,
                transaction_type='payment',
                amount=amount,
                currency=currency,
                status='pending',
                description=f'Payment for booking {booking.id}',
                reference_id=f'PAY_{payment.id}'
            )
            
            return payment
            
        except Exception as e:
            logger.error(f"Payment creation failed: {str(e)}")
            raise
    
    def confirm_payment(self, payment_id: str, payment_reference: str = None) -> bool:
        """Confirm payment (simplified for UPI)"""
        try:
            payment = Payment.objects.get(id=payment_id)
            
            # In a real implementation, you would verify with UPI gateway
            # For now, we'll simulate successful payment
            payment.status = 'completed'
            payment.paid_at = timezone.now()
            payment.gateway_payment_id = payment_reference or f'UPI_{payment.id}'
            payment.gateway_response = {
                'status': 'success',
                'payment_id': payment_reference,
                'method': 'upi'
            }
            payment.save()
            
            # Update transaction status
            transaction = payment.transactions.filter(transaction_type='payment').first()
            if transaction:
                transaction.status = 'completed'
                transaction.processed_at = timezone.now()
                transaction.gateway_transaction_id = payment_reference or f'UPI_{payment.id}'
                transaction.save()
            
            # Create guide payout
            self._create_guide_payout(payment)
            
            return True
                
        except Exception as e:
            logger.error(f"Payment confirmation failed: {str(e)}")
            return False
    
    def process_refund(self, payment_id: str, amount: Decimal, reason: str, 
                      processed_by=None) -> Refund:
        """Process refund for payment"""
        try:
            payment = Payment.objects.get(id=payment_id)
            
            if not payment.can_be_refunded():
                raise ValueError("Payment cannot be refunded")
            
            # Create refund record
            refund = Refund.objects.create(
                payment=payment,
                amount=amount,
                currency=payment.currency,
                reason=reason,
                processed_by=processed_by,
                is_automatic=processed_by is None
            )
            
            # In a real implementation, you would process refund with UPI gateway
            # For now, we'll simulate successful refund
            refund.status = 'completed'
            refund.gateway_refund_id = f'REF_{refund.id}'
            refund.processed_at = timezone.now()
            refund.gateway_response = {
                'status': 'success',
                'refund_id': f'REF_{refund.id}',
                'amount': str(amount)
            }
            refund.save()
            
            # Update payment status
            total_refunded = sum(r.amount for r in payment.refunds.filter(status='completed'))
            if total_refunded >= payment.amount:
                payment.status = 'refunded'
            else:
                payment.status = 'partially_refunded'
            payment.save()
            
            return refund
            
        except Exception as e:
            logger.error(f"Refund processing failed: {str(e)}")
            raise
    
    def _create_guide_payout(self, payment: Payment) -> GuidePayout:
        """Create guide payout for completed payment"""
        try:
            guide = payment.booking.guide
            payout_amount = payment.net_amount
            
            payout = GuidePayout.objects.create(
                guide=guide.user,  # Use guide.user instead of guide
                payment=payment,
                amount=payout_amount,
                currency=payment.currency,
                status='pending'
            )
            
            return payout
            
        except Exception as e:
            logger.error(f"Guide payout creation failed: {str(e)}")
            raise
    
    def get_payment_status(self, payment_id: str) -> str:
        """Get payment status"""
        try:
            payment = Payment.objects.get(id=payment_id)
            return payment.status
        except Payment.DoesNotExist:
            return 'not_found'
    
    def get_user_payments(self, user, status=None, limit=20, offset=0):
        """Get user payment history"""
        queryset = Payment.objects.filter(user=user)
        
        if status:
            queryset = queryset.filter(status=status)
        
        return queryset.order_by('-created_at')[offset:offset+limit]
    
    def calculate_commission(self, amount: Decimal, booking_type: str = 'trek') -> Decimal:
        """Calculate platform commission"""
        try:
            commission_rate = CommissionRate.objects.get(
                booking_type=booking_type,
                is_active=True
            )
            
            commission = amount * (commission_rate.commission_percentage / Decimal('100'))
            
            # Apply minimum/maximum limits
            if commission_rate.minimum_commission and commission < commission_rate.minimum_commission:
                commission = commission_rate.minimum_commission
            
            if commission_rate.maximum_commission and commission > commission_rate.maximum_commission:
                commission = commission_rate.maximum_commission
            
            return commission
            
        except CommissionRate.DoesNotExist:
            # Default commission rate
            return amount * Decimal('0.15')  # 15% default
    
    def create_upi_payment_link(self, payment: Payment) -> Dict[str, Any]:
        """Create UPI payment link (simplified)"""
        try:
            # In a real implementation, you would integrate with UPI gateway
            # For now, we'll return a mock UPI link
            upi_link = f"upi://pay?pa=treksherpa@paytm&pn=TrekSherpa&am={payment.amount}&cu={payment.currency}&tn=Booking {payment.booking.id}"
            
            return {
                'success': True,
                'upi_link': upi_link,
                'payment_id': str(payment.id),
                'amount': payment.amount,
                'currency': payment.currency,
                'expires_at': payment.expires_at
            }
            
        except Exception as e:
            logger.error(f"UPI payment link creation failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def verify_upi_payment(self, payment_id: str, upi_transaction_id: str) -> bool:
        """Verify UPI payment (simplified)"""
        try:
            # In a real implementation, you would verify with UPI gateway
            # For now, we'll simulate verification
            payment = Payment.objects.get(id=payment_id)
            
            # Mock verification - in real implementation, check with UPI gateway
            if upi_transaction_id and len(upi_transaction_id) > 10:
                return self.confirm_payment(payment_id, upi_transaction_id)
            
            return False
            
        except Exception as e:
            logger.error(f"UPI payment verification failed: {str(e)}")
            return False