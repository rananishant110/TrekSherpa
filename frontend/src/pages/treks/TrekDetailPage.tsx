import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { 
  MapPin, 
  Clock, 
  Users, 
  Star, 
  Mountain, 
  Calendar,
  Shield,
  Camera,
  ArrowLeft,
  Heart,
  Share2,
  CheckCircle,
  AlertTriangle,
  BookOpen,
  Ruler
} from 'lucide-react'
import apiService from '../../services/api'
import Button from '../../components/ui/Button'
import Card from '../../components/ui/Card'
import ImageGallery from '../../components/treks/ImageGallery'
import { useAuth } from '../../contexts/AuthContext'

interface TrekDetail {
  id: number
  name: string
  location: string
  state: string
  region: string
  latitude: number
  longitude: number
  altitude: number
  difficulty: string
  duration_days: number
  best_season: string
  price_per_person: string
  group_size_min: number
  group_size_max: number
  description: string
  highlights: string[]
  itinerary: string[]
  required_gear: string[]
  safety_guidelines: string[]
  images: TrekImage[]
  reviews: TrekReview[]
  average_rating?: number
  total_reviews: number
  primary_image?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

interface TrekImage {
  id: number
  image: string
  caption?: string
  is_primary: boolean
  order: number
}

interface TrekReview {
  id: number
  trek: number
  reviewer: number
  reviewer_name: string
  reviewer_username: string
  rating: number
  title: string
  comment: string
  trek_date: string
  is_verified: boolean
  created_at: string
}

const TrekDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { user } = useAuth()
  
  const [trek, setTrek] = useState<TrekDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedImage, setSelectedImage] = useState(0)
  const [showBookingForm, setShowBookingForm] = useState(false)
  const [bookingData, setBookingData] = useState({
    trek_date: '',
    group_size: 1,
    special_requests: ''
  })
  const [bookingLoading, setBookingLoading] = useState(false)
  const [bookingError, setBookingError] = useState('')
  const [bookingSuccess, setBookingSuccess] = useState(false)

  useEffect(() => {
    if (id) {
      fetchTrekDetail(parseInt(id))
    }
  }, [id])

  const fetchTrekDetail = async (trekId: number) => {
    try {
      setLoading(true)
      const response = await apiService.getTrek(trekId)
      setTrek(response)
    } catch (err: any) {
      setError('Failed to load trek details. Please try again.')
      console.error('Error fetching trek detail:', err)
    } finally {
      setLoading(false)
    }
  }

  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty) {
      case 'beginner': return 'bg-green-100 text-green-800'
      case 'intermediate': return 'bg-yellow-100 text-yellow-800'
      case 'advanced': return 'bg-orange-100 text-orange-800'
      case 'expert': return 'bg-red-100 text-red-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const getDifficultyLabel = (difficulty: string) => {
    switch (difficulty) {
      case 'beginner': return 'Beginner'
      case 'intermediate': return 'Intermediate'
      case 'advanced': return 'Advanced'
      case 'expert': return 'Expert'
      default: return difficulty
    }
  }

  const getSeasonLabel = (season: string) => {
    switch (season) {
      case 'spring': return 'Spring'
      case 'summer': return 'Summer'
      case 'monsoon': return 'Monsoon'
      case 'winter': return 'Winter'
      case 'all_year': return 'All Year'
      default: return season
    }
  }

  const handleBookingSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!user) {
      navigate('/login')
      return
    }
    
    setBookingLoading(true)
    setBookingError('')
    setBookingSuccess(false)

    try {
      const bookingPayload = {
        trek_id: Number(id),
        trek_date: bookingData.trek_date,
        group_size: bookingData.group_size,
        special_requests: bookingData.special_requests
      }

      const response = await apiService.createBookingWithGuide(bookingPayload)
      console.log('Booking created:', response)
      setBookingSuccess(true)
      
      // Show success message and redirect after 2 seconds
      setTimeout(() => {
        navigate('/bookings')
      }, 2000)
    } catch (err: any) {
      setBookingError(err.response?.data?.error || 'Booking failed. Please try again.')
      console.error('Booking error:', err)
    } finally {
      setBookingLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading trek details...</p>
        </div>
      </div>
    )
  }

  if (error || !trek) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Mountain className="h-16 w-16 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">Trek not found</h3>
          <p className="text-gray-600 mb-4">{error || 'The trek you are looking for does not exist.'}</p>
          <Button onClick={() => navigate('/treks')}>
            Back to Treks
          </Button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Back Button */}
        <Button
          variant="outline"
          onClick={() => navigate('/treks')}
          className="mb-6 flex items-center gap-2"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Treks
        </Button>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-8">
            {/* Image Gallery */}
            <Card className="overflow-hidden">
              <div className="p-4">
                <div className="flex items-center justify-between mb-4">
                  <h1 className="text-3xl font-bold text-gray-900">{trek.name}</h1>
                  <div className="flex items-center gap-2">
                    <Button variant="outline" size="sm">
                      <Heart className="h-4 w-4" />
                    </Button>
                    <Button variant="outline" size="sm">
                      <Share2 className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
                <div className="flex items-center text-gray-600 mb-6">
                  <MapPin className="h-5 w-5 mr-2" />
                  <span className="text-lg">{trek.location}</span>
                </div>
                
                {/* Image Gallery Component */}
                <ImageGallery images={trek.images} trekName={trek.name} />
              </div>
            </Card>

            {/* Trek Overview */}
            <Card>
              <div className="p-6">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">Overview</h2>
                <p className="text-gray-700 leading-relaxed">{trek.description}</p>
              </div>
            </Card>

            {/* Key Details */}
            <Card>
              <div className="p-6">
                <h2 className="text-2xl font-bold text-gray-900 mb-6">Key Details</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="space-y-4">
                    <div className="flex items-center">
                      <Clock className="h-5 w-5 text-gray-400 mr-3" />
                      <div>
                        <p className="font-medium text-gray-900">Duration</p>
                        <p className="text-gray-600">{trek.duration_days} days</p>
                      </div>
                    </div>
                    <div className="flex items-center">
                      <Mountain className="h-5 w-5 text-gray-400 mr-3" />
                      <div>
                        <p className="font-medium text-gray-900">Altitude</p>
                        <p className="text-gray-600">{trek.altitude}m</p>
                      </div>
                    </div>
                    <div className="flex items-center">
                      <Users className="h-5 w-5 text-gray-400 mr-3" />
                      <div>
                        <p className="font-medium text-gray-900">Group Size</p>
                        <p className="text-gray-600">{trek.group_size_min}-{trek.group_size_max} people</p>
                      </div>
                    </div>
                  </div>
                  <div className="space-y-4">
                    <div className="flex items-center">
                      <Calendar className="h-5 w-5 text-gray-400 mr-3" />
                      <div>
                        <p className="font-medium text-gray-900">Best Season</p>
                        <p className="text-gray-600">{getSeasonLabel(trek.best_season)}</p>
                      </div>
                    </div>
                    <div className="flex items-center">
                      <Shield className="h-5 w-5 text-gray-400 mr-3" />
                      <div>
                        <p className="font-medium text-gray-900">Difficulty</p>
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${getDifficultyColor(trek.difficulty)}`}>
                          {getDifficultyLabel(trek.difficulty)}
                        </span>
                      </div>
                    </div>
                    <div className="flex items-center">
                      <Ruler className="h-5 w-5 text-gray-400 mr-3" />
                      <div>
                        <p className="font-medium text-gray-900">Region</p>
                        <p className="text-gray-600">{trek.region}</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </Card>

            {/* Highlights */}
            <Card>
              <div className="p-6">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">Highlights</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {trek.highlights.map((highlight, index) => (
                    <div key={index} className="flex items-start">
                      <CheckCircle className="h-5 w-5 text-green-500 mr-3 mt-0.5 flex-shrink-0" />
                      <span className="text-gray-700">{highlight}</span>
                    </div>
                  ))}
                </div>
              </div>
            </Card>

            {/* Itinerary */}
            <Card>
              <div className="p-6">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">Itinerary</h2>
                <div className="space-y-4">
                  {trek.itinerary.map((day, index) => (
                    <div key={index} className="flex items-start">
                      <div className="flex-shrink-0 w-8 h-8 bg-primary-100 text-primary-600 rounded-full flex items-center justify-center text-sm font-medium mr-4">
                        {index + 1}
                      </div>
                      <div className="flex-1">
                        <p className="text-gray-700">{day}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </Card>

            {/* Required Gear */}
            <Card>
              <div className="p-6">
                <h2 className="text-2xl font-bold text-gray-900 mb-4">Required Gear</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {trek.required_gear.map((gear, index) => (
                    <div key={index} className="flex items-center">
                      <div className="w-2 h-2 bg-primary-500 rounded-full mr-3"></div>
                      <span className="text-gray-700">{gear}</span>
                    </div>
                  ))}
                </div>
              </div>
            </Card>

            {/* Safety Guidelines */}
            <Card>
              <div className="p-6">
                <h2 className="text-2xl font-bold text-gray-900 mb-4 flex items-center">
                  <AlertTriangle className="h-6 w-6 text-orange-500 mr-2" />
                  Safety Guidelines
                </h2>
                <div className="space-y-3">
                  {trek.safety_guidelines.map((guideline, index) => (
                    <div key={index} className="flex items-start">
                      <AlertTriangle className="h-4 w-4 text-orange-500 mr-3 mt-0.5 flex-shrink-0" />
                      <span className="text-gray-700">{guideline}</span>
                    </div>
                  ))}
                </div>
              </div>
            </Card>
          </div>

          {/* Booking Sidebar */}
          <div className="lg:col-span-1">
            <Card className="sticky top-8">
              <div className="p-6">
                <div className="text-center mb-6">
                  <div className="text-3xl font-bold text-primary-600 mb-2">
                    ₹{parseInt(trek.price_per_person).toLocaleString()}
                  </div>
                  <p className="text-gray-600">per person</p>
                </div>

                {!showBookingForm ? (
                  <Button
                    onClick={() => setShowBookingForm(true)}
                    className="w-full mb-4"
                    size="lg"
                  >
                    Book This Trek
                  </Button>
                ) : (
                  <form onSubmit={handleBookingSubmit} className="space-y-4">
                    {bookingSuccess && (
                      <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-4">
                        <div className="flex items-start space-x-3">
                          <svg className="h-5 w-5 text-green-400 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                          </svg>
                          <p className="text-sm text-green-600">Booking submitted successfully! Redirecting to bookings...</p>
                        </div>
                      </div>
                    )}

                    {bookingError && (
                      <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
                        <div className="flex items-start space-x-3">
                          <svg className="h-5 w-5 text-red-400 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                          </svg>
                          <p className="text-sm text-red-600">{bookingError}</p>
                        </div>
                      </div>
                    )}

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Trek Date
                      </label>
                      <input
                        type="date"
                        value={bookingData.trek_date}
                        onChange={(e) => setBookingData({...bookingData, trek_date: e.target.value})}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                        required
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Group Size
                      </label>
                      <select
                        value={bookingData.group_size}
                        onChange={(e) => setBookingData({...bookingData, group_size: parseInt(e.target.value)})}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                        required
                      >
                        {Array.from({length: trek.group_size_max - trek.group_size_min + 1}, (_, i) => {
                          const size = trek.group_size_min + i
                          return (
                            <option key={size} value={size}>
                              {size} {size === 1 ? 'person' : 'people'}
                            </option>
                          )
                        })}
                      </select>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Special Requests (Optional)
                      </label>
                      <textarea
                        value={bookingData.special_requests}
                        onChange={(e) => setBookingData({...bookingData, special_requests: e.target.value})}
                        rows={3}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                        placeholder="Any special requirements or requests..."
                      />
                    </div>

                    <div className="flex gap-2">
                      <Button
                        type="button"
                        variant="outline"
                        onClick={() => setShowBookingForm(false)}
                        className="flex-1"
                      >
                        Cancel
                      </Button>
                      <Button
                        type="submit"
                        className="flex-1"
                        disabled={bookingLoading}
                      >
                        {bookingLoading ? 'Creating Booking...' : 'Confirm Booking'}
                      </Button>
                    </div>
                  </form>
                )}

                <div className="mt-6 pt-6 border-t border-gray-200">
                  <div className="text-center">
                    <p className="text-sm text-gray-600 mb-2">Need help?</p>
                    <Button variant="outline" size="sm" className="w-full">
                      Contact Support
                    </Button>
                  </div>
                </div>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </div>
  )
}

export default TrekDetailPage