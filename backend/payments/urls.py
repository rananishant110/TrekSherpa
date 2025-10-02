from django.urls import path
from . import views

urlpatterns = [
    # Payment processing
    path('create/', views.PaymentCreateView.as_view(), name='payment-create'),
    path('confirm-upi/', views.confirm_upi_payment, name='confirm-upi-payment'),
    path('list/', views.PaymentListView.as_view(), name='payment-list'),
    path('<uuid:id>/', views.PaymentDetailView.as_view(), name='payment-detail'),
    path('<uuid:payment_id>/status/', views.payment_status, name='payment-status'),
    
    # Refunds
    path('refunds/create/', views.RefundCreateView.as_view(), name='refund-create'),
    path('refunds/list/', views.RefundListView.as_view(), name='refund-list'),
    
    # Transactions
    path('transactions/', views.TransactionListView.as_view(), name='transaction-list'),
    
    # Payment methods
    path('methods/', views.PaymentMethodListView.as_view(), name='payment-method-list'),
    path('methods/<uuid:id>/', views.PaymentMethodDetailView.as_view(), name='payment-method-detail'),
    
    # Summary and utilities
    path('summary/', views.payment_summary, name='payment-summary'),
    path('methods/available/', views.available_payment_methods, name='available-payment-methods'),
    
    # Guide payouts
    path('guide/payouts/', views.GuidePayoutListView.as_view(), name='guide-payout-list'),
    path('guide/earnings/', views.guide_earnings, name='guide-earnings'),
]