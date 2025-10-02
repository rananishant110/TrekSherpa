from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router for viewsets (if any)
router = DefaultRouter()

urlpatterns = [
    # Booking endpoints
    path('', views.BookingListView.as_view(), name='booking-list'),
    path('<int:pk>/', views.BookingDetailView.as_view(), name='booking-detail'),
    path('create/', views.BookingCreateView.as_view(), name='booking-create'),
    path('create-with-guide/', views.create_booking_with_guide, name='booking-create-with-guide'),
    path('<int:pk>/update/', views.BookingUpdateView.as_view(), name='booking-update'),
    path('<int:booking_id>/cancel/', views.cancel_booking, name='booking-cancel'),
    path('available-guides/', views.available_guides, name='available-guides'),
    path('stats/', views.booking_stats, name='booking-stats'),
    
    # Booking message endpoints
    path('<int:booking_id>/messages/', views.BookingMessageListView.as_view(), name='booking-message-list'),
    path('<int:booking_id>/messages/create/', views.BookingMessageCreateView.as_view(), name='booking-message-create'),
]

# Include router URLs
urlpatterns += router.urls
