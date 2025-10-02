import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Calendar, MapPin, Users, Clock, Star, CheckCircle, XCircle, AlertCircle } from 'lucide-react'
import apiService from '../../services/api'
import Button from '../../components/ui/Button'
import Card from '../../components/ui/Card'
import { useAuth } from '../../contexts/AuthContext'

interface Booking {
  id: number
  booking_id: string
  trek: {
    id: number
    name: string
    location: string
    difficulty: string
    duration_days: number
    price_per_person: string
  }
  guide: {
    id: number
    user: {
      first_name: string
      last_name: string
      username: string
    }
    rating: number
    total_reviews: number
  }
  trek_date: string
  group_size: number
  total_amount: string
  final_amount: string
  eco_discount: string
  status: 'pending' | 'confirmed' | 'cancelled' | 'completed'
  payment_status: 'pending' | 'paid' | 'refunded'
  special_requests: string
  created_at: string
}

const BookingsPage: React.FC = () => {
  const { user } = useAuth()
  const [bookings, setBookings] = useState<Booking[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchBookings()
  }, [])

  const fetchBookings = async () => {
    try {
      setLoading(true)
      const response = await apiService.getBookings()
      console.log('Bookings response:', response)
      setBookings(response.results || [])
    } catch (err: any) {
      setError('Failed to load bookings. Please try again.')
      console.error('Error fetching bookings:', err)
    } finally {
      setLoading(false)
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'confirmed': return 'bg-green-100 text-green-800'
      case 'pending': return 'bg-yellow-100 text-yellow-800'
      case 'cancelled': return 'bg-red-100 text-red-800'
      case 'completed': return 'bg-blue-100 text-blue-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'confirmed': return <CheckCircle className="h-4 w-4" />
      case 'pending': return <Clock className="h-4 w-4" />
      case 'cancelled': return <XCircle className="h-4 w-4" />
      case 'completed': return <CheckCircle className="h-4 w-4" />
      default: return <AlertCircle className="h-4 w-4" />
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    })
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading your bookings...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">My Bookings</h1>
          <p className="text-gray-600">Manage your trek bookings and view booking history</p>
        </div>

        {/* Error State */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <p className="text-red-600">{error}</p>
            <Button
              onClick={fetchBookings}
              className="mt-2"
              size="sm"
            >
              Try Again
            </Button>
          </div>
        )}

        {/* Bookings List */}
        {!loading && bookings.length === 0 ? (
          <Card className="text-center py-12">
            <Calendar className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No bookings yet</h3>
            <p className="text-gray-600 mb-6">
              Start your adventure by booking your first trek!
            </p>
            <Link to="/treks">
              <Button>
                Browse Treks
              </Button>
            </Link>
          </Card>
        ) : (
          <div className="space-y-6">
            {bookings.map((booking, index) => {
              console.log(`Booking ${index}:`, booking)
              return (
              <Card key={booking.id} className="p-6">
                <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between">
                  {/* Booking Info */}
                  <div className="flex-1">
                    <div className="flex items-start justify-between mb-4">
                      <div>
                        <h3 className="text-xl font-semibold text-gray-900 mb-1">
                          {booking.trek.name}
                        </h3>
                        <div className="flex items-center text-gray-600 mb-2">
                          <MapPin className="h-4 w-4 mr-1" />
                          <span className="text-sm">{booking.trek.location}</span>
                        </div>
                        <p className="text-sm text-gray-500">
                          Booking ID: {booking.booking_id}
                        </p>
                      </div>
                      <div className="flex items-center space-x-2">
                        <span className={`px-2 py-1 rounded-full text-xs font-medium flex items-center ${getStatusColor(booking.status)}`}>
                          {getStatusIcon(booking.status)}
                          <span className="ml-1 capitalize">{booking.status}</span>
                        </span>
                      </div>
                    </div>

                    {/* Booking Details */}
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
                      <div className="flex items-center text-gray-600">
                        <Calendar className="h-4 w-4 mr-2" />
                        <span className="text-sm">{formatDate(booking.trek_date)}</span>
                      </div>
                      <div className="flex items-center text-gray-600">
                        <Users className="h-4 w-4 mr-2" />
                        <span className="text-sm">{booking.group_size} people</span>
                      </div>
                      <div className="flex items-center text-gray-600">
                        <Clock className="h-4 w-4 mr-2" />
                        <span className="text-sm">{booking.trek.duration_days} days</span>
                      </div>
                      <div className="flex items-center text-gray-600">
                        <Star className="h-4 w-4 mr-2" />
                        <span className="text-sm">
                          {booking.guide?.user ? 
                            `${booking.guide.user.first_name || ''} ${booking.guide.user.last_name || ''}`.trim() || booking.guide.user.username :
                            'Guide not assigned'
                          }
                          {booking.guide?.rating && ` (${booking.guide.rating.toFixed(1)})`}
                        </span>
                      </div>
                    </div>

                    {/* Special Requests */}
                    {booking.special_requests && (
                      <div className="mb-4">
                        <p className="text-sm text-gray-600">
                          <strong>Special Requests:</strong> {booking.special_requests}
                        </p>
                      </div>
                    )}

                    {/* Pricing */}
                    <div className="flex items-center justify-between">
                      <div>
                        <span className="text-2xl font-bold text-primary-600">
                          ₹{parseInt(booking.final_amount).toLocaleString()}
                        </span>
                        {booking.eco_discount && parseFloat(booking.eco_discount) > 0 && (
                          <span className="text-sm text-green-600 ml-2">
                            (₹{parseInt(booking.eco_discount).toLocaleString()} eco discount applied)
                          </span>
                        )}
                      </div>
                      <div className="text-sm text-gray-500">
                        Payment: <span className="capitalize">{booking.payment_status}</span>
                      </div>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="mt-4 lg:mt-0 lg:ml-6 flex flex-col space-y-2">
                    <Link to={`/treks/${booking.trek.id}`}>
                      <Button variant="outline" size="sm" className="w-full">
                        View Trek Details
                      </Button>
                    </Link>
                    {booking.payment_status === 'pending' && (
                      <Link to={`/payment/${booking.id}`}>
                        <Button variant="primary" size="sm" className="w-full">
                          Pay Now
                        </Button>
                      </Link>
                    )}
                    {booking.status === 'pending' && booking.payment_status === 'paid' && (
                      <Button
                        variant="outline"
                        size="sm"
                        className="w-full text-red-600 border-red-300 hover:bg-red-50"
                        onClick={() => {
                          // TODO: Implement cancel booking
                          console.log('Cancel booking:', booking.id)
                        }}
                      >
                        Cancel Booking
                      </Button>
                    )}
                  </div>
                </div>
              </Card>
              )
            })}
          </div>
        )}
      </div>
    </div>
  )
}

export default BookingsPage