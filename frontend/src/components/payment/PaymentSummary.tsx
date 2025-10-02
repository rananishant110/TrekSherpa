import React from 'react'
import { Payment, Booking } from '../../types'

interface PaymentSummaryProps {
  payment: Payment
  booking?: Booking
  showBreakdown?: boolean
}

const PaymentSummary: React.FC<PaymentSummaryProps> = ({ 
  payment, 
  booking, 
  showBreakdown = true 
}) => {
  const formatCurrency = (amount: number, currency: string = 'INR') => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: currency,
      minimumFractionDigits: 0,
      maximumFractionDigits: 2,
    }).format(amount)
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-IN', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'text-green-600 bg-green-100'
      case 'pending':
        return 'text-yellow-600 bg-yellow-100'
      case 'processing':
        return 'text-blue-600 bg-blue-100'
      case 'failed':
        return 'text-red-600 bg-red-100'
      case 'cancelled':
        return 'text-gray-600 bg-gray-100'
      case 'refunded':
        return 'text-purple-600 bg-purple-100'
      case 'partially_refunded':
        return 'text-orange-600 bg-orange-100'
      default:
        return 'text-gray-600 bg-gray-100'
    }
  }

  const getStatusText = (status: string) => {
    switch (status) {
      case 'completed':
        return 'Completed'
      case 'pending':
        return 'Pending'
      case 'processing':
        return 'Processing'
      case 'failed':
        return 'Failed'
      case 'cancelled':
        return 'Cancelled'
      case 'refunded':
        return 'Refunded'
      case 'partially_refunded':
        return 'Partially Refunded'
      default:
        return status
    }
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900">Payment Summary</h3>
        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(payment.status)}`}>
          {getStatusText(payment.status)}
        </span>
      </div>

      <div className="space-y-4">
        {/* Payment Details */}
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <span className="text-gray-500">Payment ID</span>
            <p className="font-mono text-gray-900">{payment.id}</p>
          </div>
          <div>
            <span className="text-gray-500">Payment Method</span>
            <p className="text-gray-900 capitalize">{payment.payment_method}</p>
          </div>
          <div>
            <span className="text-gray-500">Created</span>
            <p className="text-gray-900">{formatDate(payment.created_at)}</p>
          </div>
          {payment.paid_at && (
            <div>
              <span className="text-gray-500">Paid</span>
              <p className="text-gray-900">{formatDate(payment.paid_at)}</p>
            </div>
          )}
        </div>

        {/* Amount Breakdown */}
        {showBreakdown && (
          <div className="border-t pt-4">
            <h4 className="text-sm font-medium text-gray-900 mb-3">Amount Breakdown</h4>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Trek Amount</span>
                <span className="text-gray-900">{formatCurrency(payment.amount, payment.currency)}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Platform Commission</span>
                <span className="text-gray-900">{formatCurrency(payment.platform_commission, payment.currency)}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Eco Discount</span>
                <span className="text-green-600">-{formatCurrency(0, payment.currency)}</span>
              </div>
              <div className="border-t pt-2">
                <div className="flex justify-between text-base font-semibold">
                  <span className="text-gray-900">Total Amount</span>
                  <span className="text-gray-900">{formatCurrency(payment.amount, payment.currency)}</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Booking Details */}
        {booking && (
          <div className="border-t pt-4">
            <h4 className="text-sm font-medium text-gray-900 mb-3">Booking Details</h4>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Trek</span>
                <span className="text-gray-900">{booking.trek_name}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Guide</span>
                <span className="text-gray-900">{booking.guide_name}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Trek Date</span>
                <span className="text-gray-900">{formatDate(booking.trek_date)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Group Size</span>
                <span className="text-gray-900">{booking.group_size} people</span>
              </div>
            </div>
          </div>
        )}

        {/* Gateway Details */}
        {payment.gateway_payment_id && (
          <div className="border-t pt-4">
            <h4 className="text-sm font-medium text-gray-900 mb-3">Transaction Details</h4>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-600">Gateway Payment ID</span>
                <span className="font-mono text-gray-900">{payment.gateway_payment_id}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Net Amount</span>
                <span className="text-gray-900">{formatCurrency(payment.net_amount, payment.currency)}</span>
              </div>
            </div>
          </div>
        )}

        {/* Expiry Warning */}
        {payment.status === 'pending' && payment.expires_at && (
          <div className="bg-yellow-50 border border-yellow-200 rounded-md p-3">
            <div className="flex">
              <svg className="w-5 h-5 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.725-1.36 3.49 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
              </svg>
              <div className="ml-3">
                <p className="text-sm text-yellow-800">
                  This payment will expire on {formatDate(payment.expires_at)}. Please complete the payment before then.
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default PaymentSummary
