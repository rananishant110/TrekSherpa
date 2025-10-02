from django.db import models
from django.contrib.auth import get_user_model
from decimal import Decimal
import uuid

User = get_user_model()


class Booking(models.Model):
    """Booking model for trek bookings"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
        ('refunded', 'Refunded'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    booking_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    trek = models.ForeignKey('treks.Trek', on_delete=models.CASCADE)
    guide = models.ForeignKey('guides.Guide', on_delete=models.CASCADE, null=True, blank=True)
    
    booking_date = models.DateTimeField(auto_now_add=True)
    trek_date = models.DateField()
    group_size = models.PositiveIntegerField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    eco_discount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    final_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    
    special_requests = models.TextField(blank=True)
    emergency_contacts = models.JSONField(default=list)
    
    # Payment details
    payment_id = models.CharField(max_length=200, blank=True)
    payment_method = models.CharField(max_length=50, blank=True)
    payment_date = models.DateTimeField(null=True, blank=True)
    
    # Cancellation
    cancellation_reason = models.TextField(blank=True)
    cancellation_date = models.DateTimeField(null=True, blank=True)
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Booking {self.booking_id} - {self.user.username} - {self.trek.name}"
    
    class Meta:
        verbose_name = "Booking"
        verbose_name_plural = "Bookings"
        ordering = ['-created_at']


class BookingParticipant(models.Model):
    """Individual participants in a booking"""
    
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='participants')
    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    phone = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=15, blank=True)
    medical_conditions = models.TextField(blank=True)
    dietary_restrictions = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.name} - {self.booking.booking_id}"
    
    class Meta:
        verbose_name = "Booking Participant"
        verbose_name_plural = "Booking Participants"


class BookingMessage(models.Model):
    """Messages between users and guides for bookings"""
    
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Message from {self.sender.username} - {self.booking.booking_id}"
    
    class Meta:
        verbose_name = "Booking Message"
        verbose_name_plural = "Booking Messages"
        ordering = ['created_at']