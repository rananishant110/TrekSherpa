import React, { useState, useEffect, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Payment, Booking, AvailablePaymentMethod } from '../../types'
import apiService from '../../services/api'
import PaymentMethodSelector from '../../components/payment/PaymentMethodSelector'
import UpiPayment from '../../components/payment/UpiPayment'
import PaymentSummaryComponent from '../../components/payment/PaymentSummary'
import { useAuth } from '../../contexts/AuthContext'

const PaymentPage: React.FC = () => {
  const { bookingId } = useParams<{ bookingId: string }>()
  const navigate = useNavigate()
  const { user, isAuthenticated } = useAuth()
  
  const [booking, setBooking] = useState<Booking | null>(null)
  const [payment, setPayment] = useState<Payment | null>(null)
  const [selectedMethod, setSelectedMethod] = useState<string>('upi')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [step, setStep] = useState<'method' | 'payment' | 'success'>('method')
  const [isCreatingPayment, setIsCreatingPayment] = useState(false)
  const [upiData, setUpiData] = useState<any>(null)
  const hasInitiatedPayment = useRef(false)
  const componentMounted = useRef(true)

  // Initialize payment creation only once when component mounts
  useEffect(() => {
    console.log('PaymentPage component mounted:', { 
      bookingId, 
      isAuthenticated, 
      hasInitiatedPayment: hasInitiatedPayment.current,
      user: user?.username
    })
    
    if (bookingId && isAuthenticated && !hasInitiatedPayment.current) {
      console.log('Starting payment creation...')
      hasInitiatedPayment.current = true
      fetchBookingAndCreatePayment()
    } else if (!isAuthenticated) {
      console.log('User not authenticated, showing error')
      setError('Please log in to access payment page')
      setLoading(false)
    } else if (!bookingId) {
      console.log('No booking ID provided')
      setError('No booking ID provided')
      setLoading(false)
    } else {
      console.log('Payment already initiated or other condition not met')
      setLoading(false)
    }

    // Cleanup function
    return () => {
      componentMounted.current = false
      setIsCreatingPayment(false)
    }
  }, []) // Empty dependency array - only run once on mount

  const fetchBookingAndCreatePayment = async () => {
    console.log('fetchBookingAndCreatePayment called')
    
    // Prevent multiple simultaneous calls
    if (isCreatingPayment) {
      console.log('Payment creation already in progress, skipping...')
      return
    }

    // Check if component is still mounted
    if (!componentMounted.current) {
      console.log('Component unmounted, skipping payment creation...')
      return
    }

    try {
      console.log('Setting loading states...')
      setIsCreatingPayment(true)
      setLoading(true)
      
      // Fetch booking details
      console.log('Fetching booking:', bookingId)
      const bookingResponse = await apiService.getBooking(parseInt(bookingId!))
      console.log('Booking response:', bookingResponse)
      
      setBooking(bookingResponse)
      
      // Create payment
      console.log('Creating payment for booking:', bookingResponse.id)
      const paymentResponse = await apiService.createPayment({
        booking: bookingResponse.id,
        amount: bookingResponse.final_amount,
        currency: 'INR',
        payment_method: selectedMethod
      })
      
      console.log('Payment response:', paymentResponse)
      
      setPayment(paymentResponse.payment)
      setUpiData(paymentResponse.upi_payment)
      setStep('payment')
      
    } catch (err: any) {
      console.error('Error creating payment:', err)
      console.error('Error response:', err.response?.data)
      setError(err.response?.data?.error || err.response?.data?.detail || 'Failed to create payment')
    } finally {
      setLoading(false)
      setIsCreatingPayment(false)
    }
  }

  const handleMethodSelect = (method: string) => {
    setSelectedMethod(method)
  }

  const handlePaymentSuccess = (updatedPayment: Payment) => {
    setPayment(updatedPayment)
    setStep('success')
    
    // Redirect to bookings page after 3 seconds
    setTimeout(() => {
      navigate('/bookings')
    }, 3000)
  }

  const handlePaymentError = (error: string) => {
    setError(error)
  }

  const handleRetry = () => {
    setError('')
    setStep('method')
    setIsCreatingPayment(false) // Reset the flag
    hasInitiatedPayment.current = false // Reset the ref
    componentMounted.current = true // Ensure component is marked as mounted
    if (booking) {
      fetchBookingAndCreatePayment()
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Creating payment...</p>
        </div>
      </div>
    )
  }

  if (error && !payment) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="max-w-md mx-auto bg-white rounded-lg shadow-lg p-6 text-center">
          <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Payment Error</h3>
          <p className="text-gray-600 mb-4">{error}</p>
          <button
            onClick={handleRetry}
            className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700"
          >
            Try Again
          </button>
        </div>
      </div>
    )
  }

  if (step === 'success' && payment) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="max-w-md mx-auto bg-white rounded-lg shadow-lg p-6 text-center">
          <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">Payment Successful!</h3>
          <p className="text-gray-600 mb-4">
            Your payment of ₹{payment.amount} has been processed successfully.
          </p>
          <p className="text-sm text-gray-500 mb-4">
            Redirecting to bookings page...
          </p>
          <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600 mx-auto"></div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Complete Payment</h1>
          <p className="mt-2 text-gray-600">Secure payment for your trek booking</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Payment Method Selection */}
          <div className="space-y-6">
            {step === 'method' && (
              <PaymentMethodSelector
                selectedMethod={selectedMethod}
                onMethodSelect={handleMethodSelect}
                amount={booking?.final_amount || 0}
                currency="INR"
              />
            )}

            {step === 'payment' && payment && (
              <div className="space-y-6">
                {selectedMethod === 'upi' && (
                  <UpiPayment
                    payment={payment}
                    upiData={upiData}
                    onPaymentSuccess={handlePaymentSuccess}
                    onPaymentError={handlePaymentError}
                  />
                )}
                
                {selectedMethod === 'card' && (
                  <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
                    <div className="w-16 h-16 bg-yellow-100 rounded-full flex items-center justify-center mx-auto mb-4">
                      <svg className="w-8 h-8 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
                      </svg>
                    </div>
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">Card Payment</h3>
                    <p className="text-gray-600 mb-4">Card payment integration coming soon</p>
                    <button
                      onClick={() => setStep('method')}
                      className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700"
                    >
                      Choose Different Method
                    </button>
                  </div>
                )}

                {selectedMethod === 'netbanking' && (
                  <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
                    <div className="w-16 h-16 bg-yellow-100 rounded-full flex items-center justify-center mx-auto mb-4">
                      <svg className="w-8 h-8 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
                      </svg>
                    </div>
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">Net Banking</h3>
                    <p className="text-gray-600 mb-4">Net banking integration coming soon</p>
                    <button
                      onClick={() => setStep('method')}
                      className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700"
                    >
                      Choose Different Method
                    </button>
                  </div>
                )}
              </div>
            )}

            {error && (
              <div className="bg-red-50 border border-red-200 rounded-md p-4">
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
          </div>

          {/* Payment Summary */}
          <div>
            {payment && (
              <PaymentSummaryComponent
                payment={payment}
                booking={booking || undefined}
                showBreakdown={true}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default PaymentPage
