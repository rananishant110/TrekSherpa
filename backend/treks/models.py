from django.db import models
from django.contrib.auth import get_user_model
from decimal import Decimal

User = get_user_model()


class Trek(models.Model):
    """Trek model for trekking destinations"""
    
    DIFFICULTY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert'),
    ]
    
    SEASON_CHOICES = [
        ('spring', 'Spring'),
        ('summer', 'Summer'),
        ('monsoon', 'Monsoon'),
        ('winter', 'Winter'),
        ('all_year', 'All Year'),
    ]
    
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    state = models.CharField(max_length=100)
    region = models.CharField(max_length=100)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    altitude = models.PositiveIntegerField()  # in meters
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES)
    duration_days = models.PositiveIntegerField()
    best_season = models.CharField(max_length=20, choices=SEASON_CHOICES)
    description = models.TextField()
    highlights = models.JSONField(default=list)
    itinerary = models.JSONField(default=list)
    required_gear = models.JSONField(default=list)
    safety_guidelines = models.JSONField(default=list)
    price_per_person = models.DecimalField(max_digits=10, decimal_places=2)
    group_size_min = models.PositiveIntegerField(default=1)
    group_size_max = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - {self.location}"
    
    class Meta:
        verbose_name = "Trek"
        verbose_name_plural = "Treks"


class TrekImage(models.Model):
    """Images for treks"""
    
    trek = models.ForeignKey(Trek, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='treks/')
    caption = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        verbose_name = "Trek Image"
        verbose_name_plural = "Trek Images"
        ordering = ['order']
    
    def __str__(self):
        return f"{self.trek.name} - Image {self.order}"


class TrekReview(models.Model):
    """Reviews for treks"""
    
    trek = models.ForeignKey(Trek, on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='trek_reviews')
    rating = models.PositiveIntegerField(choices=[(i, i) for i in range(1, 6)])
    title = models.CharField(max_length=200)
    comment = models.TextField()
    trek_date = models.DateField()
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Trek Review"
        verbose_name_plural = "Trek Reviews"
        unique_together = ['trek', 'reviewer', 'trek_date']
    
    def __str__(self):
        return f"{self.reviewer.username} - {self.trek.name} ({self.rating}/5)"