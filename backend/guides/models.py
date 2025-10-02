from django.db import models
from django.contrib.auth import get_user_model
from decimal import Decimal

User = get_user_model()


class Guide(models.Model):
    """Guide model for trekking professionals"""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='guide_profile')
    bio = models.TextField()
    experience_years = models.PositiveIntegerField()
    phone = models.CharField(max_length=15)
    languages = models.JSONField(default=list)
    specializations = models.JSONField(default=list)
    certifications = models.JSONField(default=list)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_reviews = models.PositiveIntegerField(default=0)
    completed_treks = models.PositiveIntegerField(default=0)
    response_time_hours = models.PositiveIntegerField(default=24)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    verification_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('under_review', 'Under Review'),
            ('verified', 'Verified'),
            ('rejected', 'Rejected'),
        ],
        default='pending'
    )
    verification_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - Guide"
    
    class Meta:
        verbose_name = "Guide"
        verbose_name_plural = "Guides"


class GuideAvailability(models.Model):
    """Guide availability calendar"""
    
    guide = models.ForeignKey(Guide, on_delete=models.CASCADE, related_name='availability')
    date = models.DateField()
    is_available = models.BooleanField(default=True)
    max_bookings = models.PositiveIntegerField(default=1)
    current_bookings = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Guide Availability"
        verbose_name_plural = "Guide Availabilities"
        unique_together = ['guide', 'date']
    
    def __str__(self):
        return f"{self.guide.user.get_full_name()} - {self.date}"


class GuideReview(models.Model):
    """Reviews for guides"""
    
    guide = models.ForeignKey(Guide, on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='guide_reviews')
    rating = models.PositiveIntegerField(choices=[(i, i) for i in range(1, 6)])
    title = models.CharField(max_length=200)
    comment = models.TextField()
    trek_date = models.DateField()
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Guide Review"
        verbose_name_plural = "Guide Reviews"
        unique_together = ['guide', 'reviewer', 'trek_date']
    
    def __str__(self):
        return f"{self.reviewer.username} - {self.guide.user.get_full_name()} ({self.rating}/5)"