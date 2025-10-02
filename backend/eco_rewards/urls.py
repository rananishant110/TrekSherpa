from django.urls import path
from . import views

urlpatterns = [
    # Eco activities
    path('activities/', views.EcoActivityListView.as_view(), name='eco-activity-list'),
    
    # Waste items
    path('waste-items/', views.WasteItemListView.as_view(), name='waste-item-list'),
    
    # Eco rewards
    path('rewards/', views.EcoRewardListView.as_view(), name='eco-reward-list'),
    path('rewards/redeem/', views.redeem_eco_reward, name='redeem-eco-reward'),
    
    # Trash collection
    path('trash-collection/submit/', views.submit_trash_collection, name='submit-trash-collection'),
    path('trash-collection/stats/', views.user_eco_stats, name='user-eco-stats'),
    
    # Environmental impact
    path('impact/', views.global_eco_impact, name='global-eco-impact'),
]
