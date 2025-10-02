# Eco-Friendly Rewards System: Implementation Guide

## Overview
This guide provides detailed implementation instructions for TrekSherpa's eco-friendly rewards system, including Django models, API endpoints, and frontend integration.

## Django Models Implementation

### 1. Eco-Activity Models
```python
# apps/eco_rewards/models.py
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class EcoActivity(models.Model):
    """Model for eco-friendly activity opt-in"""
    booking = models.OneToOneField('bookings.Booking', on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    guide = models.ForeignKey('guides.Guide', on_delete=models.CASCADE)
    
    participate = models.BooleanField(default=False)
    equipment_needed = models.JSONField(default=list)  # ['trash_bags', 'gloves']
    special_requests = models.TextField(blank=True)
    
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('active', 'Active'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled')
        ],
        default='pending'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Eco Activity"
        verbose_name_plural = "Eco Activities"
    
    def __str__(self):
        return f"Eco Activity - {self.booking.trek.name}"

class TrashCollection(models.Model):
    """Model for trash collection tracking"""
    eco_activity = models.ForeignKey(EcoActivity, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    guide = models.ForeignKey('guides.Guide', on_delete=models.CASCADE)
    
    collection_date = models.DateTimeField()
    location_latitude = models.DecimalField(max_digits=9, decimal_places=6)
    location_longitude = models.DecimalField(max_digits=9, decimal_places=6)
    location_address = models.CharField(max_length=500)
    
    total_weight = models.DecimalField(max_digits=8, decimal_places=2)
    collection_notes = models.TextField(blank=True)
    
    verification_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('verified', 'Verified'),
            ('rejected', 'Rejected')
        ],
        default='pending'
    )
    
    verified_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='verified_collections'
    )
    verification_notes = models.TextField(blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Trash Collection"
        verbose_name_plural = "Trash Collections"
    
    def __str__(self):
        return f"Collection - {self.user.username} - {self.collection_date}"

class WasteItem(models.Model):
    """Model for individual waste items in collection"""
    collection = models.ForeignKey(TrashCollection, on_delete=models.CASCADE, related_name='waste_items')
    
    category = models.CharField(
        max_length=20,
        choices=[
            ('plastic', 'Plastic'),
            ('organic', 'Organic'),
            ('non_biodegradable', 'Non-Biodegradable'),
            ('hazardous', 'Hazardous')
        ]
    )
    
    weight_estimate = models.DecimalField(max_digits=6, decimal_places=2)
    description = models.CharField(max_length=200)
    
    class Meta:
        verbose_name = "Waste Item"
        verbose_name_plural = "Waste Items"
    
    def __str__(self):
        return f"{self.get_category_display()} - {self.weight_estimate}kg"

class CollectionPhoto(models.Model):
    """Model for photos associated with trash collection"""
    collection = models.ForeignKey(TrashCollection, on_delete=models.CASCADE, related_name='photos')
    waste_item = models.ForeignKey(WasteItem, on_delete=models.CASCADE, null=True, blank=True)
    
    photo = models.ImageField(upload_to='eco_collections/')
    photo_type = models.CharField(
        max_length=20,
        choices=[
            ('before', 'Before Collection'),
            ('after', 'After Collection'),
            ('waste_item', 'Waste Item'),
            ('location', 'Location')
        ]
    )
    
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Collection Photo"
        verbose_name_plural = "Collection Photos"

class EcoReward(models.Model):
    """Model for eco-friendly rewards and discounts"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    reward_type = models.CharField(
        max_length=20,
        choices=[
            ('discount', 'Discount'),
            ('credit', 'Credit'),
            ('voucher', 'Voucher'),
            ('badge', 'Badge')
        ]
    )
    
    reward_value = models.DecimalField(max_digits=10, decimal_places=2)
    reward_description = models.CharField(max_length=200)
    
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('active', 'Active'),
            ('used', 'Used'),
            ('expired', 'Expired')
        ],
        default='active'
    )
    
    expires_at = models.DateTimeField(null=True, blank=True)
    used_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Eco Reward"
        verbose_name_plural = "Eco Rewards"
    
    def __str__(self):
        return f"{self.user.username} - {self.get_reward_type_display()}"

class EnvironmentalImpact(models.Model):
    """Model for tracking user's environmental impact"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    total_collections = models.IntegerField(default=0)
    total_weight_collected = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_volume_collected = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    carbon_footprint_reduction = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    eco_score = models.IntegerField(default=0)
    
    current_tier = models.CharField(
        max_length=20,
        choices=[
            ('eco_warrior', 'Eco Warrior'),
            ('eco_champion', 'Eco Champion'),
            ('eco_ambassador', 'Eco Ambassador'),
            ('eco_legend', 'Eco Legend')
        ],
        default='eco_warrior'
    )
    
    badges = models.JSONField(default=list)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Environmental Impact"
        verbose_name_plural = "Environmental Impacts"
    
    def __str__(self):
        return f"{self.user.username} - {self.get_current_tier_display()}"
```

### 2. Django Admin Configuration
```python
# apps/eco_rewards/admin.py
from django.contrib import admin
from .models import EcoActivity, TrashCollection, WasteItem, CollectionPhoto, EcoReward, EnvironmentalImpact

@admin.register(EcoActivity)
class EcoActivityAdmin(admin.ModelAdmin):
    list_display = ['booking', 'user', 'guide', 'participate', 'status', 'created_at']
    list_filter = ['participate', 'status', 'created_at']
    search_fields = ['user__username', 'guide__user__username', 'booking__trek__name']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(TrashCollection)
class TrashCollectionAdmin(admin.ModelAdmin):
    list_display = ['user', 'guide', 'collection_date', 'total_weight', 'verification_status']
    list_filter = ['verification_status', 'collection_date']
    search_fields = ['user__username', 'guide__user__username']
    readonly_fields = ['created_at']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'guide')

@admin.register(WasteItem)
class WasteItemAdmin(admin.ModelAdmin):
    list_display = ['collection', 'category', 'weight_estimate', 'description']
    list_filter = ['category']
    search_fields = ['description', 'collection__user__username']

@admin.register(EcoReward)
class EcoRewardAdmin(admin.ModelAdmin):
    list_display = ['user', 'reward_type', 'reward_value', 'status', 'created_at']
    list_filter = ['reward_type', 'status', 'created_at']
    search_fields = ['user__username', 'reward_description']
    readonly_fields = ['created_at']

@admin.register(EnvironmentalImpact)
class EnvironmentalImpactAdmin(admin.ModelAdmin):
    list_display = ['user', 'total_collections', 'total_weight_collected', 'current_tier', 'eco_score']
    list_filter = ['current_tier']
    search_fields = ['user__username']
    readonly_fields = ['last_updated']
```

## API Endpoints Implementation

### 1. Django REST Framework Serializers
```python
# apps/eco_rewards/serializers.py
from rest_framework import serializers
from .models import EcoActivity, TrashCollection, WasteItem, CollectionPhoto, EcoReward, EnvironmentalImpact

class EcoActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = EcoActivity
        fields = '__all__'
        read_only_fields = ['user', 'guide', 'created_at', 'updated_at']

class WasteItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = WasteItem
        fields = '__all__'

class CollectionPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = CollectionPhoto
        fields = '__all__'

class TrashCollectionSerializer(serializers.ModelSerializer):
    waste_items = WasteItemSerializer(many=True, read_only=True)
    photos = CollectionPhotoSerializer(many=True, read_only=True)
    
    class Meta:
        model = TrashCollection
        fields = '__all__'
        read_only_fields = ['user', 'guide', 'created_at']

class EcoRewardSerializer(serializers.ModelSerializer):
    class Meta:
        model = EcoReward
        fields = '__all__'
        read_only_fields = ['created_at']

class EnvironmentalImpactSerializer(serializers.ModelSerializer):
    class Meta:
        model = EnvironmentalImpact
        fields = '__all__'
        read_only_fields = ['last_updated']
```

### 2. API Views
```python
# apps/eco_rewards/views.py
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import EcoActivity, TrashCollection, EcoReward, EnvironmentalImpact
from .serializers import EcoActivitySerializer, TrashCollectionSerializer, EcoRewardSerializer, EnvironmentalImpactSerializer
from .services import EcoRewardService, EnvironmentalImpactService

class EcoActivityViewSet(viewsets.ModelViewSet):
    serializer_class = EcoActivitySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return EcoActivity.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def opt_in(self, request):
        """Opt-in for eco-friendly activity"""
        booking_id = request.data.get('booking_id')
        equipment_needed = request.data.get('equipment_needed', [])
        special_requests = request.data.get('special_requests', '')
        
        # Create or update eco-activity
        eco_activity, created = EcoActivity.objects.get_or_create(
            booking_id=booking_id,
            defaults={
                'user': request.user,
                'participate': True,
                'equipment_needed': equipment_needed,
                'special_requests': special_requests
            }
        )
        
        if not created:
            eco_activity.participate = True
            eco_activity.equipment_needed = equipment_needed
            eco_activity.special_requests = special_requests
            eco_activity.save()
        
        serializer = self.get_serializer(eco_activity)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class TrashCollectionViewSet(viewsets.ModelViewSet):
    serializer_class = TrashCollectionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return TrashCollection.objects.filter(user=self.request.user)
    
    def create(self, request, *args, **kwargs):
        """Submit trash collection"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Create collection
        collection = serializer.save(user=request.user)
        
        # Process waste items
        waste_items_data = request.data.get('waste_items', [])
        for item_data in waste_items_data:
            WasteItem.objects.create(collection=collection, **item_data)
        
        # Process photos
        photos_data = request.data.get('photos', [])
        for photo_data in photos_data:
            CollectionPhoto.objects.create(collection=collection, **photo_data)
        
        # Calculate rewards
        reward_service = EcoRewardService()
        rewards = reward_service.calculate_rewards(collection)
        
        # Update environmental impact
        impact_service = EnvironmentalImpactService()
        impact_service.update_impact(request.user, collection)
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    def verify(self, request, pk=None):
        """Verify trash collection (guide/admin)"""
        collection = self.get_object()
        verified = request.data.get('verified', False)
        verification_notes = request.data.get('verification_notes', '')
        
        collection.verification_status = 'verified' if verified else 'rejected'
        collection.verified_by = request.user
        collection.verification_notes = verification_notes
        collection.save()
        
        if verified:
            # Process rewards after verification
            reward_service = EcoRewardService()
            reward_service.process_rewards(collection)
        
        return Response({'status': 'verified' if verified else 'rejected'})

class EcoRewardViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = EcoRewardSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return EcoReward.objects.filter(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def redeem(self, request, pk=None):
        """Redeem eco reward"""
        reward = self.get_object()
        
        if reward.status != 'active':
            return Response({'error': 'Reward not available'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Process redemption logic
        reward.status = 'used'
        reward.used_at = timezone.now()
        reward.save()
        
        return Response({'status': 'redeemed'})

class EnvironmentalImpactViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = EnvironmentalImpactSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return EnvironmentalImpact.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def leaderboard(self, request):
        """Get environmental impact leaderboard"""
        period = request.query_params.get('period', 'monthly')
        category = request.query_params.get('category', 'trekkers')
        
        # Implement leaderboard logic
        leaderboard = EnvironmentalImpactService().get_leaderboard(period, category)
        return Response(leaderboard)
```

## Business Logic Services

### 1. Eco Reward Service
```python
# apps/eco_rewards/services.py
from decimal import Decimal
from .models import EcoReward, EnvironmentalImpact
from django.utils import timezone
from datetime import timedelta

class EcoRewardService:
    """Service for calculating and processing eco rewards"""
    
    def calculate_rewards(self, collection):
        """Calculate rewards based on trash collection"""
        weight = collection.total_weight
        rewards = []
        
        # Basic participation reward
        if weight >= 1:
            rewards.append({
                'type': 'discount',
                'value': 5,
                'description': 'Basic Eco Participation (1-2kg)'
            })
        
        # Moderate participation reward
        if weight >= 3:
            rewards.append({
                'type': 'discount',
                'value': 10,
                'description': 'Moderate Eco Participation (3-5kg)'
            })
        
        # High participation reward
        if weight >= 6:
            rewards.append({
                'type': 'discount',
                'value': 15,
                'description': 'High Eco Participation (6+kg)'
            })
        
        return rewards
    
    def process_rewards(self, collection):
        """Process and create rewards for verified collection"""
        rewards = self.calculate_rewards(collection)
        
        for reward_data in rewards:
            EcoReward.objects.create(
                user=collection.user,
                reward_type=reward_data['type'],
                reward_value=reward_data['value'],
                reward_description=reward_data['description'],
                expires_at=timezone.now() + timedelta(days=365)
            )
    
    def apply_discount(self, booking, user):
        """Apply eco discount to booking"""
        available_rewards = EcoReward.objects.filter(
            user=user,
            reward_type='discount',
            status='active'
        ).order_by('-reward_value')
        
        if available_rewards.exists():
            reward = available_rewards.first()
            discount_amount = (booking.total_amount * reward.reward_value) / 100
            booking.eco_discount = discount_amount
            booking.save()
            
            reward.status = 'used'
            reward.used_at = timezone.now()
            reward.save()
            
            return discount_amount
        
        return 0

class EnvironmentalImpactService:
    """Service for tracking environmental impact"""
    
    def update_impact(self, user, collection):
        """Update user's environmental impact"""
        impact, created = EnvironmentalImpact.objects.get_or_create(user=user)
        
        impact.total_collections += 1
        impact.total_weight_collected += collection.total_weight
        impact.eco_score += self.calculate_eco_score(collection)
        
        # Update tier based on collections
        impact.current_tier = self.calculate_tier(impact.total_collections)
        
        impact.save()
    
    def calculate_eco_score(self, collection):
        """Calculate eco score for collection"""
        base_score = 10
        weight_bonus = collection.total_weight * 2
        category_bonus = len(collection.waste_items.all()) * 5
        
        return base_score + weight_bonus + category_bonus
    
    def calculate_tier(self, total_collections):
        """Calculate user tier based on total collections"""
        if total_collections >= 30:
            return 'eco_legend'
        elif total_collections >= 16:
            return 'eco_ambassador'
        elif total_collections >= 6:
            return 'eco_champion'
        else:
            return 'eco_warrior'
    
    def get_leaderboard(self, period, category):
        """Get environmental impact leaderboard"""
        # Implement leaderboard logic based on period and category
        queryset = EnvironmentalImpact.objects.all()
        
        if period == 'monthly':
            # Filter for current month
            pass
        elif period == 'yearly':
            # Filter for current year
            pass
        
        return queryset.order_by('-eco_score')[:10]
```

## Frontend Integration

### 1. React Components
```typescript
// components/eco/EcoActivityOptIn.tsx
import React, { useState } from 'react';
import { Checkbox, Button, Form, Input, Select } from 'antd';

interface EcoActivityOptInProps {
  bookingId: string;
  onOptIn: (data: EcoActivityData) => void;
}

interface EcoActivityData {
  participate: boolean;
  equipment_needed: string[];
  special_requests: string;
}

const EcoActivityOptIn: React.FC<EcoActivityOptInProps> = ({ bookingId, onOptIn }) => {
  const [participate, setParticipate] = useState(false);
  const [equipment, setEquipment] = useState<string[]>([]);
  const [specialRequests, setSpecialRequests] = useState('');

  const equipmentOptions = [
    { label: 'Trash Bags', value: 'trash_bags' },
    { label: 'Gloves', value: 'gloves' },
    { label: 'Tongs', value: 'tongs' },
    { label: 'Safety Vest', value: 'safety_vest' }
  ];

  const handleSubmit = () => {
    onOptIn({
      participate,
      equipment_needed: equipment,
      special_requests: specialRequests
    });
  };

  return (
    <div className="eco-activity-opt-in">
      <h3>🌱 Eco-Friendly Activity</h3>
      <p>Help keep our trails clean and earn rewards!</p>
      
      <Form onFinish={handleSubmit}>
        <Form.Item>
          <Checkbox
            checked={participate}
            onChange={(e) => setParticipate(e.target.checked)}
          >
            I want to participate in eco-friendly trash collection
          </Checkbox>
        </Form.Item>

        {participate && (
          <>
            <Form.Item label="Equipment Needed">
              <Select
                mode="multiple"
                placeholder="Select equipment"
                value={equipment}
                onChange={setEquipment}
                options={equipmentOptions}
              />
            </Form.Item>

            <Form.Item label="Special Requests">
              <Input.TextArea
                value={specialRequests}
                onChange={(e) => setSpecialRequests(e.target.value)}
                placeholder="Any special requirements or notes"
              />
            </Form.Item>
          </>
        )}

        <Form.Item>
          <Button type="primary" htmlType="submit">
            {participate ? 'Opt In' : 'Skip'}
          </Button>
        </Form.Item>
      </Form>
    </div>
  );
};

export default EcoActivityOptIn;
```

### 2. Trash Collection Form
```typescript
// components/eco/TrashCollectionForm.tsx
import React, { useState } from 'react';
import { Form, Input, Button, Upload, Select, InputNumber } from 'antd';
import { CameraOutlined, EnvironmentOutlined } from '@ant-design/icons';

interface TrashCollectionFormProps {
  onSubmit: (data: TrashCollectionData) => void;
}

interface TrashCollectionData {
  collection_date: string;
  location: {
    latitude: number;
    longitude: number;
    address: string;
  };
  waste_items: WasteItem[];
  total_weight: number;
  collection_notes: string;
}

interface WasteItem {
  category: string;
  weight_estimate: number;
  description: string;
}

const TrashCollectionForm: React.FC<TrashCollectionFormProps> = ({ onSubmit }) => {
  const [form] = Form.useForm();
  const [wasteItems, setWasteItems] = useState<WasteItem[]>([]);
  const [photos, setPhotos] = useState<string[]>([]);

  const wasteCategories = [
    { label: 'Plastic', value: 'plastic' },
    { label: 'Organic', value: 'organic' },
    { label: 'Non-Biodegradable', value: 'non_biodegradable' },
    { label: 'Hazardous', value: 'hazardous' }
  ];

  const addWasteItem = () => {
    setWasteItems([...wasteItems, {
      category: 'plastic',
      weight_estimate: 0,
      description: ''
    }]);
  };

  const updateWasteItem = (index: number, field: keyof WasteItem, value: any) => {
    const updated = [...wasteItems];
    updated[index] = { ...updated[index], [field]: value };
    setWasteItems(updated);
  };

  const removeWasteItem = (index: number) => {
    setWasteItems(wasteItems.filter((_, i) => i !== index));
  };

  const handleSubmit = (values: any) => {
    const totalWeight = wasteItems.reduce((sum, item) => sum + item.weight_estimate, 0);
    
    onSubmit({
      ...values,
      waste_items: wasteItems,
      total_weight: totalWeight,
      photos: photos
    });
  };

  return (
    <div className="trash-collection-form">
      <h3>🗑️ Submit Trash Collection</h3>
      
      <Form form={form} onFinish={handleSubmit} layout="vertical">
        <Form.Item label="Collection Date" name="collection_date" required>
          <Input type="datetime-local" />
        </Form.Item>

        <Form.Item label="Location" required>
          <Input.Group compact>
            <Form.Item name={['location', 'latitude']} noStyle>
              <Input placeholder="Latitude" style={{ width: '50%' }} />
            </Form.Item>
            <Form.Item name={['location', 'longitude']} noStyle>
              <Input placeholder="Longitude" style={{ width: '50%' }} />
            </Form.Item>
          </Input.Group>
          <Form.Item name={['location', 'address']} noStyle>
            <Input placeholder="Address" />
          </Form.Item>
        </Form.Item>

        <div className="waste-items">
          <h4>Waste Items</h4>
          {wasteItems.map((item, index) => (
            <div key={index} className="waste-item">
              <Select
                value={item.category}
                onChange={(value) => updateWasteItem(index, 'category', value)}
                options={wasteCategories}
                style={{ width: '30%', marginRight: '10px' }}
              />
              <InputNumber
                value={item.weight_estimate}
                onChange={(value) => updateWasteItem(index, 'weight_estimate', value)}
                placeholder="Weight (kg)"
                style={{ width: '30%', marginRight: '10px' }}
              />
              <Input
                value={item.description}
                onChange={(e) => updateWasteItem(index, 'description', e.target.value)}
                placeholder="Description"
                style={{ width: '30%', marginRight: '10px' }}
              />
              <Button onClick={() => removeWasteItem(index)}>Remove</Button>
            </div>
          ))}
          <Button onClick={addWasteItem}>Add Waste Item</Button>
        </div>

        <Form.Item label="Photos">
          <Upload
            listType="picture-card"
            fileList={photos.map((photo, index) => ({
              uid: index.toString(),
              name: `photo-${index}.jpg`,
              url: photo
            }))}
            onChange={({ fileList }) => setPhotos(fileList.map(file => file.url || file.thumbUrl))}
          >
            <div>
              <CameraOutlined />
              <div>Upload Photos</div>
            </div>
          </Upload>
        </Form.Item>

        <Form.Item label="Notes" name="collection_notes">
          <Input.TextArea placeholder="Any additional notes about the collection" />
        </Form.Item>

        <Form.Item>
          <Button type="primary" htmlType="submit" size="large">
            Submit Collection
          </Button>
        </Form.Item>
      </Form>
    </div>
  );
};

export default TrashCollectionForm;
```

### 3. Environmental Impact Dashboard
```typescript
// components/eco/EnvironmentalImpactDashboard.tsx
import React from 'react';
import { Card, Progress, Statistic, Row, Col, Badge } from 'antd';
import { EnvironmentOutlined, TrophyOutlined, LeafOutlined } from '@ant-design/icons';

interface EnvironmentalImpactDashboardProps {
  impact: {
    total_collections: number;
    total_weight_collected: number;
    eco_score: number;
    current_tier: string;
    badges: string[];
  };
}

const EnvironmentalImpactDashboard: React.FC<EnvironmentalImpactDashboardProps> = ({ impact }) => {
  const tierColors = {
    'eco_warrior': '#52c41a',
    'eco_champion': '#1890ff',
    'eco_ambassador': '#722ed1',
    'eco_legend': '#fa8c16'
  };

  const tierNames = {
    'eco_warrior': 'Eco Warrior',
    'eco_champion': 'Eco Champion',
    'eco_ambassador': 'Eco Ambassador',
    'eco_legend': 'Eco Legend'
  };

  return (
    <div className="environmental-impact-dashboard">
      <h2>🌱 Your Environmental Impact</h2>
      
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Total Collections"
              value={impact.total_collections}
              prefix={<EnvironmentOutlined />}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Weight Collected"
              value={impact.total_weight_collected}
              suffix="kg"
              prefix={<LeafOutlined />}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Eco Score"
              value={impact.eco_score}
              prefix={<TrophyOutlined />}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <div className="tier-display">
              <Badge
                color={tierColors[impact.current_tier]}
                text={tierNames[impact.current_tier]}
                style={{ fontSize: '16px' }}
              />
            </div>
          </Card>
        </Col>
      </Row>

      <Card title="Achievements" style={{ marginTop: '16px' }}>
        <div className="badges">
          {impact.badges.map((badge, index) => (
            <Badge key={index} count={badge} style={{ marginRight: '8px' }} />
          ))}
        </div>
      </Card>
    </div>
  );
};

export default EnvironmentalImpactDashboard;
```

## Database Migrations

### 1. Initial Migration
```python
# apps/eco_rewards/migrations/0001_initial.py
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
        ('bookings', '0001_initial'),
        ('guides', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='EcoActivity',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('participate', models.BooleanField(default=False)),
                ('equipment_needed', models.JSONField(default=list)),
                ('special_requests', models.TextField(blank=True)),
                ('status', models.CharField(choices=[('pending', 'Pending'), ('active', 'Active'), ('completed', 'Completed'), ('cancelled', 'Cancelled')], default='pending', max_length=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('booking', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, to='bookings.booking')),
                ('guide', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='guides.guide')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='auth.user')),
            ],
            options={
                'verbose_name': 'Eco Activity',
                'verbose_name_plural': 'Eco Activities',
            },
        ),
        # ... additional model migrations
    ]
```

This implementation guide provides a comprehensive foundation for building TrekSherpa's eco-friendly rewards system, including database models, API endpoints, business logic, and frontend components. The system encourages environmental conservation while providing tangible rewards to users, creating a win-win situation for both the platform and the environment.
