from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json


@require_http_methods(["GET"])
def home_view(request):
    """Home page API view"""
    return JsonResponse({
        'message': 'Welcome to TrekSherpa API!',
        'version': '1.0.0',
        'status': 'active',
        'endpoints': {
            'treks': '/api/treks/',
            'guides': '/api/guides/',
            'bookings': '/api/bookings/',
            'users': '/api/users/',
            'admin': '/admin/',
            'docs': '/api/docs/'
        },
        'features': [
            'Trek Discovery',
            'Guide Management',
            'Booking System',
            'Eco Rewards',
            'User Reviews'
        ]
    })


@require_http_methods(["GET"])
def health_check(request):
    """Health check endpoint"""
    return JsonResponse({
        'status': 'healthy',
        'service': 'TrekSherpa Backend',
        'version': '1.0.0'
    })
