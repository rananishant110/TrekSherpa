from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Sum, Count
from django.utils import timezone
from .models import EcoActivity, TrashCollection, WasteItem, CollectionPhoto, EcoReward, EnvironmentalImpact
from .serializers import (
    EcoActivitySerializer, TrashCollectionSerializer, WasteItemSerializer,
    EcoRewardSerializer, EnvironmentalImpactSerializer
)


class EcoActivityListView(generics.ListAPIView):
    """List all eco activities"""
    queryset = EcoActivity.objects.filter(is_active=True)
    serializer_class = EcoActivitySerializer


class WasteItemListView(generics.ListAPIView):
    """List all waste items"""
    queryset = WasteItem.objects.all()
    serializer_class = WasteItemSerializer


class EcoRewardListView(generics.ListAPIView):
    """List all available eco rewards"""
    queryset = EcoReward.objects.filter(status='active')
    serializer_class = EcoRewardSerializer


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_trash_collection(request):
    """Submit a trash collection record"""
    try:
        data = request.data
        trek_id = data.get('trek_id')
        location = data.get('location', '')
        collection_date = data.get('collection_date')
        total_weight = data.get('total_weight', 0)
        total_items = data.get('total_items', 0)
        collection_notes = data.get('collection_notes', '')
        waste_items_data = data.get('waste_items', [])
        
        # Validate required fields
        if not trek_id:
            return Response({
                'error': 'trek_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if not collection_date:
            return Response({
                'error': 'collection_date is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get trek
        from treks.models import Trek
        trek = get_object_or_404(Trek, id=trek_id, is_active=True)
        
        # Create trash collection record
        collection = TrashCollection.objects.create(
            user=request.user,
            trek=trek,
            location=location,
            collection_date=collection_date,
            total_weight=total_weight,
            total_items=total_items,
            collection_notes=collection_notes
        )
        
        # Add waste items
        for item_data in waste_items_data:
            WasteItem.objects.create(
                collection=collection,
                item_type=item_data.get('item_type'),
                quantity=item_data.get('quantity', 1),
                weight=item_data.get('weight', 0),
                description=item_data.get('description', '')
            )
        
        # Calculate points (simplified calculation)
        collection.points_earned = int(float(total_weight) * 10) + total_items * 2
        collection.save()
        
        # Update environmental impact
        impact, created = EnvironmentalImpact.objects.get_or_create(pk=1)
        impact.update_impact()
        
        serializer = TrashCollectionSerializer(collection)
        return Response({
            'message': 'Trash collection submitted successfully',
            'collection': serializer.data,
            'points_earned': collection.points_earned
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_eco_stats(request):
    """Get user's eco-friendly statistics"""
    user = request.user
    
    # Get user's collections
    collections = TrashCollection.objects.filter(user=user, status='verified')
    
    stats = {
        'user_id': user.id,
        'total_collections': collections.count(),
        'total_points': collections.aggregate(Sum('points_earned'))['points_earned__sum'] or 0,
        'total_weight_kg': collections.aggregate(Sum('total_weight'))['total_weight__sum'] or 0,
        'total_items': collections.aggregate(Sum('total_items'))['total_items__sum'] or 0,
        'recent_collections': TrashCollectionSerializer(collections.order_by('-created_at')[:5], many=True).data
    }
    
    return Response(stats, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([])
def global_eco_impact(request):
    """Get global environmental impact statistics"""
    try:
        # Calculate global impact from all verified collections
        collections = TrashCollection.objects.filter(status='verified')
        
        total_weight = collections.aggregate(Sum('total_weight'))['total_weight__sum'] or 0
        total_points = collections.aggregate(Sum('points_earned'))['points_earned__sum'] or 0
        total_collections = collections.count()
        
        impact_data = {
            'total_trash_collected_kg': float(total_weight),
            'total_points_awarded': total_points,
            'total_collections': total_collections,
            'last_updated': timezone.now()
        }
        
        return Response(impact_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def redeem_eco_reward(request):
    """Redeem an eco reward"""
    try:
        reward_id = request.data.get('reward_id')
        
        if not reward_id:
            return Response({
                'error': 'reward_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        reward = get_object_or_404(EcoReward, id=reward_id, status='active')
        
        # Get user's total points
        user_collections = TrashCollection.objects.filter(user=request.user, status='verified')
        user_points = user_collections.aggregate(Sum('points_earned'))['points_earned__sum'] or 0
        
        if user_points < reward.points_required:
            return Response({
                'error': 'Insufficient points to redeem this reward'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # TODO: Implement actual reward redemption logic
        # For now, just return success
        
        return Response({
            'message': 'Reward redeemed successfully',
            'reward': EcoRewardSerializer(reward).data,
            'remaining_points': user_points - reward.points_required
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
