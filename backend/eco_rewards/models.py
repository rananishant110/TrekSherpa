from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class EcoActivity(models.Model):
    """Model for eco-friendly activities"""
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    points_per_activity = models.PositiveIntegerField(
        default=10,
        validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Eco Activity"
        verbose_name_plural = "Eco Activities"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class TrashCollection(models.Model):
    """Model for trash collection activities during treks"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='trash_collections'
    )
    trek = models.ForeignKey(
        'treks.Trek',
        on_delete=models.CASCADE,
        related_name='trash_collections'
    )
    location = models.CharField(max_length=200)
    collection_date = models.DateField()
    
    # Collection details
    total_weight = models.DecimalField(max_digits=8, decimal_places=2, help_text="Weight in kg")
    total_items = models.PositiveIntegerField(default=0)
    collection_notes = models.TextField(blank=True, null=True)
    
    # Verification
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_collections'
    )
    verification_notes = models.TextField(blank=True, null=True)
    
    # Points and rewards
    points_earned = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Trash Collection"
        verbose_name_plural = "Trash Collections"
        ordering = ['-created_at']
        unique_together = ['user', 'trek', 'collection_date']
    
    def __str__(self):
        return f"{self.user.username} - {self.trek.name} ({self.collection_date})"


class WasteItem(models.Model):
    """Model for individual waste items collected"""
    
    ITEM_TYPES = [
        ('plastic_bottles', 'Plastic Bottles'),
        ('plastic_bags', 'Plastic Bags'),
        ('food_wrappers', 'Food Wrappers'),
        ('cigarette_butts', 'Cigarette Butts'),
        ('aluminum_cans', 'Aluminum Cans'),
        ('glass_bottles', 'Glass Bottles'),
        ('paper', 'Paper'),
        ('other', 'Other'),
    ]
    
    collection = models.ForeignKey(
        TrashCollection,
        on_delete=models.CASCADE,
        related_name='waste_items'
    )
    item_type = models.CharField(max_length=50, choices=ITEM_TYPES)
    quantity = models.PositiveIntegerField(default=1)
    weight = models.DecimalField(max_digits=6, decimal_places=2, help_text="Weight in kg")
    description = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Waste Item"
        verbose_name_plural = "Waste Items"
        ordering = ['collection', 'item_type']
    
    def __str__(self):
        return f"{self.collection} - {self.get_item_type_display()} ({self.quantity})"


class CollectionPhoto(models.Model):
    """Model for photos of trash collection"""
    
    collection = models.ForeignKey(
        TrashCollection,
        on_delete=models.CASCADE,
        related_name='photos'
    )
    photo = models.ImageField(upload_to='eco_rewards/collection_photos/')
    caption = models.CharField(max_length=200, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Collection Photo"
        verbose_name_plural = "Collection Photos"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.collection} - Photo {self.id}"


class EcoReward(models.Model):
    """Model for eco rewards earned by users"""
    
    REWARD_TYPES = [
        ('discount', 'Discount'),
        ('points', 'Points'),
        ('badge', 'Badge'),
        ('certificate', 'Certificate'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('used', 'Used'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='eco_rewards'
    )
    reward_type = models.CharField(max_length=20, choices=REWARD_TYPES)
    points_used = models.PositiveIntegerField()
    discount_amount = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Discount amount in INR"
    )
    booking = models.ForeignKey(
        'bookings.Booking',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='eco_rewards'
    )
    used_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    reward_code = models.CharField(max_length=50, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Eco Reward"
        verbose_name_plural = "Eco Rewards"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_reward_type_display()} ({self.points_used} points)"


class EnvironmentalImpact(models.Model):
    """Model for tracking user's environmental impact"""
    
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='environmental_impact'
    )
    
    # Collection statistics
    total_collections = models.PositiveIntegerField(default=0)
    total_weight = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Total weight in kg")
    total_items = models.PositiveIntegerField(default=0)
    
    # Impact metrics
    total_points = models.PositiveIntegerField(default=0)
    carbon_offset = models.DecimalField(max_digits=8, decimal_places=2, default=0, help_text="Carbon offset in kg CO2")
    trees_saved = models.DecimalField(max_digits=6, decimal_places=2, default=0, help_text="Equivalent trees saved")
    
    # Achievements
    achievements = models.JSONField(default=list, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Environmental Impact"
        verbose_name_plural = "Environmental Impacts"
        ordering = ['-total_points']
    
    def __str__(self):
        return f"{self.user.username} - Environmental Impact"
    
    def calculate_carbon_offset(self):
        """Calculate carbon offset based on collected waste"""
        # Rough estimate: 1kg of plastic waste = 2.5kg CO2 offset
        return float(self.total_weight) * 2.5
    
    def calculate_trees_saved(self):
        """Calculate equivalent trees saved"""
        # Rough estimate: 1kg of waste = 0.1 trees saved
        return float(self.total_weight) * 0.1