from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router for viewsets (if any)
router = DefaultRouter()

urlpatterns = [
    # Trek endpoints
    path('', views.TrekListView.as_view(), name='trek-list'),
    path('<int:id>/', views.TrekDetailView.as_view(), name='trek-detail'),
    path('create/', views.TrekCreateView.as_view(), name='trek-create'),
    path('<int:id>/update/', views.TrekUpdateView.as_view(), name='trek-update'),
    
    # Trek statistics and special endpoints
    path('<int:trek_id>/stats/', views.trek_stats, name='trek-stats'),
    path('featured/', views.featured_treks, name='featured-treks'),
    path('destinations/popular/', views.popular_destinations, name='popular-destinations'),
    
    # Trek review endpoints
    path('<int:trek_id>/reviews/', views.TrekReviewListView.as_view(), name='trek-review-list'),
    path('<int:trek_id>/reviews/<int:pk>/', views.TrekReviewDetailView.as_view(), name='trek-review-detail'),
]

# Include router URLs
urlpatterns += router.urls
