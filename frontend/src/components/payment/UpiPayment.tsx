import React, { useState, useEffect } from 'react'
import { UpiPaymentData, Payment } from '../../types'
import apiService from '../../services/api'

interface UpiPaymentProps {
  payment: Payment
  upiData?: UpiPaymentData
  onPaymentSuccess: (payment: Payment) => void
  onPaymentError: (error: string) => void
}

const UpiPayment: React.FC<UpiPaymentProps> = ({ payment, upiData: propUpiData, onPaymentSuccess, onPaymentError }) => {
  const [upiData, setUpiData] = useState<UpiPaymentData | null>(null)
  const [upiTransactionId, setUpiTransactionId] = useState('')
  const [isProcessing, setIsProcessing] = useState(false)
  const [error, setError] = useState('')
  const [timeLeft, setTimeLeft] = useState(0)

  useEffect(() => {
    // Use UPI data from props or create fallback
    if (propUpiData) {
      setUpiData(propUpiData)
      setTimeLeft(15 * 60) // 15 minutes
    } else {
      // Fallback: create UPI payment link from existing payment
      createUpiPaymentLink()
    }
  }, [payment, propUpiData])

  useEffect(() => {
    if (timeLeft > 0) {
      const timer = setTimeout(() => setTimeLeft(timeLeft - 1), 1000)
      return () => clearTimeout(timer)
    }
  }, [timeLeft])

  const createUpiPaymentLink = () => {
    try {
      // Create UPI payment link for the existing payment (mock implementation)
      const upiLink = `upi://pay?pa=treksherpa@paytm&pn=TrekSherpa&am=${payment.amount}&cu=${payment.currency}&tn=Booking ${payment.booking}`
      
      setUpiData({
        success: true,
        upi_link: upiLink,
        payment_id: payment.id,
        amount: payment.amount,
        currency: payment.currency,
        expires_at: new Date(Date.now() + 15 * 60 * 1000).toISOString() // 15 minutes from now
      })
      
      // Set timer for payment expiry (15 minutes)
      setTimeLeft(15 * 60)
    } catch (err: any) {
      setError('Failed to create UPI payment link')
    }
  }

  const handleConfirmPayment = async () => {
    if (!upiTransactionId.trim()) {
      setError('Please enter UPI transaction ID')
      return
    }

    setIsProcessing(true)
    setError('')

    try {
      const response = await apiService.confirmUpiPayment(payment.id, upiTransactionId)
      onPaymentSuccess(response.payment)
    } catch (err: any) {
      setError(err.response?.data?.error || 'Payment confirmation failed')
      onPaymentError(err.response?.data?.error || 'Payment confirmation failed')
    } finally {
      setIsProcessing(false)
    }
  }

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const copyUpiLink = () => {
    if (upiData?.upi_link) {
      navigator.clipboard.writeText(upiData.upi_link)
    }
  }

  if (!upiData) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        <span className="ml-2">Creating UPI payment...</span>
      </div>
    )
  }

  return (
    <div className="max-w-md mx-auto bg-white rounded-lg shadow-lg p-6">
      <div className="text-center mb-6">
        <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg className="w-8 h-8 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
          </svg>
        </div>
        <h3 className="text-xl font-semibold text-gray-900 mb-2">UPI Payment</h3>
        <p className="text-gray-600">Complete your payment using UPI</p>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-md p-4 mb-4">
          <div className="flex">
            <svg className="w-5 h-5 text-red-400" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
            </svg>
            <div className="ml-3">
              <p className="text-sm text-red-800">{error}</p>
            </div>
          </div>
        </div>
      )}

      <div className="bg-gray-50 rounded-lg p-4 mb-6">
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm font-medium text-gray-700">Amount</span>
          <span className="text-lg font-semibold text-gray-900">₹{payment.amount}</span>
        </div>
        <div className="flex justify-between items-center text-sm text-gray-600">
          <span>Payment ID</span>
          <span className="font-mono">{payment.id.slice(0, 8)}...</span>
        </div>
        {timeLeft > 0 && (
          <div className="flex justify-between items-center text-sm text-orange-600 mt-2">
            <span>Expires in</span>
            <span className="font-mono">{formatTime(timeLeft)}</span>
          </div>
        )}
      </div>

      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            UPI Transaction ID
          </label>
          <input
            type="text"
            value={upiTransactionId}
            onChange={(e) => setUpiTransactionId(e.target.value)}
            placeholder="Enter UPI transaction ID"
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
          <p className="text-xs text-gray-500 mt-1">
            Enter the transaction ID from your UPI app
          </p>
        </div>

        <div className="space-y-2">
          <p className="text-sm font-medium text-gray-700">Payment Instructions:</p>
          <ol className="text-sm text-gray-600 space-y-1 list-decimal list-inside">
            <li>Open your UPI app (PhonePe, Google Pay, Paytm, etc.)</li>
            <li>Scan the QR code or use the UPI link below</li>
            <li>Complete the payment</li>
            <li>Enter the transaction ID above</li>
            <li>Click "Confirm Payment"</li>
          </ol>
        </div>

        {upiData.upi_link && (
          <div className="bg-blue-50 border border-blue-200 rounded-md p-3">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-blue-900">UPI Link</p>
                <p className="text-xs text-blue-700 break-all">{upiData.upi_link}</p>
              </div>
              <button
                onClick={copyUpiLink}
                className="ml-2 px-3 py-1 text-xs bg-blue-600 text-white rounded hover:bg-blue-700"
              >
                Copy
              </button>
            </div>
          </div>
        )}

        <button
          onClick={handleConfirmPayment}
          disabled={isProcessing || !upiTransactionId.trim() || timeLeft === 0}
          className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center"
        >
          {isProcessing ? (
            <>
              <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Confirming...
            </>
          ) : (
            'Confirm Payment'
          )}
        </button>
      </div>
    </div>
  )
}

export default UpiPayment
