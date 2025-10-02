from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router for viewsets (if any)
router = DefaultRouter()

urlpatterns = [
    # Guide endpoints
    path('', views.GuideListView.as_view(), name='guide-list'),
    path('<int:id>/', views.GuideDetailView.as_view(), name='guide-detail'),
    path('create/', views.GuideCreateView.as_view(), name='guide-create'),
    path('<int:id>/update/', views.GuideUpdateView.as_view(), name='guide-update'),
    path('my-profile/', views.my_guide_profile, name='my-guide-profile'),
    
    # Guide statistics and special endpoints
    path('<int:guide_id>/stats/', views.guide_stats, name='guide-stats'),
    path('top/', views.top_guides, name='top-guides'),
    
    # Guide availability endpoints
    path('<int:guide_id>/availability/', views.GuideAvailabilityListView.as_view(), name='guide-availability-list'),
    path('<int:guide_id>/availability/<int:pk>/', views.GuideAvailabilityDetailView.as_view(), name='guide-availability-detail'),
    
    # Guide review endpoints
    path('<int:guide_id>/reviews/', views.GuideReviewListView.as_view(), name='guide-review-list'),
    path('<int:guide_id>/reviews/<int:pk>/', views.GuideReviewDetailView.as_view(), name='guide-review-detail'),
]

# Include router URLs
urlpatterns += router.urls
