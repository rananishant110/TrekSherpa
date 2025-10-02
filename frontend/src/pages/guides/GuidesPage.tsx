import React, { useState, useEffect } from 'react'
import { Star, Clock, Award, Users, Filter, Search } from 'lucide-react'
import apiService from '../../services/api'
import Button from '../../components/ui/Button'
import Card from '../../components/ui/Card'
import Input from '../../components/ui/Input'

interface Guide {
  id: number
  guide_name: string
  guide_username: string
  phone: string
  experience_years: number
  languages: string[]
  specializations: string[]
  rating: string
  total_reviews: number
  is_verified: boolean
  verification_status: string
  is_active: boolean
}

const GuidesPage: React.FC = () => {
  const [guides, setGuides] = useState<Guide[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedSpecialization, setSelectedSpecialization] = useState('')
  const [showFilters, setShowFilters] = useState(false)

  const specializations = [
    'dharamshala',
    'high altitude',
    'cultural',
    'nature',
    'adventure',
    'mountaineering',
    'safety'
  ]

  useEffect(() => {
    fetchGuides()
  }, [])

  const fetchGuides = async () => {
    try {
      setLoading(true)
      const response: any = await apiService.getGuides()
      const guidesData = (response.results || []).map((guide: any) => ({
        id: guide.id,
        guide_name: guide.guide_name,
        guide_username: guide.guide_username,
        phone: guide.phone,
        experience_years: guide.experience_years,
        languages: guide.languages || [],
        specializations: guide.specializations || [],
        rating: guide.rating,
        total_reviews: guide.total_reviews,
        is_verified: guide.is_verified,
        verification_status: guide.verification_status,
        is_active: guide.is_active
      }))
      setGuides(guidesData)
    } catch (err: any) {
      setError('Failed to load guides. Please try again.')
      console.error('Error fetching guides:', err)
    } finally {
      setLoading(false)
    }
  }

  const filteredGuides = guides.filter(guide => {
    const guideName = guide.guide_name || ''
    const guideUsername = guide.guide_username || ''
    const specializations = guide.specializations || []
    
    const matchesSearch = guideName.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         guideUsername.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesSpecialization = !selectedSpecialization || 
                                 specializations.some(spec => 
                                   spec.toLowerCase().includes(selectedSpecialization.toLowerCase())
                                 )
    
    return matchesSearch && matchesSpecialization
  })

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading guides...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Find Your Perfect Guide
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Connect with verified local trekking professionals who know the mountains like the back of their hand
          </p>
        </div>

        {/* Search and Filters */}
        <div className="bg-white rounded-lg shadow-sm p-6 mb-8">
          <div className="flex flex-col lg:flex-row gap-4">
            {/* Search */}
            <div className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
                <Input
                  type="text"
                  placeholder="Search guides by name or expertise..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>

            {/* Filter Toggle */}
            <Button
              variant="outline"
              onClick={() => setShowFilters(!showFilters)}
              className="flex items-center gap-2"
            >
              <Filter className="h-4 w-4" />
              Filters
            </Button>
          </div>

          {/* Filters */}
          {showFilters && (
            <div className="mt-6 pt-6 border-t border-gray-200">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Specialization
                  </label>
                  <select
                    value={selectedSpecialization}
                    onChange={(e) => setSelectedSpecialization(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                  >
                    <option value="">All Specializations</option>
                    {specializations.map(spec => (
                      <option key={spec} value={spec}>
                        {spec.charAt(0).toUpperCase() + spec.slice(1).replace('_', ' ')}
                      </option>
                    ))}
                  </select>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Results Count */}
        <div className="mb-6">
          <p className="text-gray-600">
            Showing {filteredGuides.length} of {guides.length} guides
          </p>
        </div>

        {/* Error State */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <p className="text-red-600">{error}</p>
            <Button
              onClick={fetchGuides}
              className="mt-2"
              size="sm"
            >
              Try Again
            </Button>
          </div>
        )}

        {/* Guides Grid */}
        {filteredGuides.length === 0 ? (
          <div className="text-center py-12">
            <Users className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No guides found</h3>
            <p className="text-gray-600 mb-4">
              Try adjusting your search criteria or filters
            </p>
            <Button
              onClick={() => {
                setSearchTerm('')
                setSelectedSpecialization('')
              }}
              variant="outline"
            >
              Clear Filters
            </Button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredGuides.map((guide) => (
              <Card key={guide.id} className="p-6 hover:shadow-lg transition-shadow">
                {/* Guide Header */}
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <h3 className="text-xl font-semibold text-gray-900 mb-1">
                      {guide.guide_name || 'Guide'}
                    </h3>
                    <p className="text-gray-600 text-sm">@{guide.guide_username}</p>
                  </div>
                  {guide.is_verified && (
                    <div className="flex items-center text-green-600">
                      <Award className="h-5 w-5 mr-1" />
                      <span className="text-sm font-medium">Verified</span>
                    </div>
                  )}
                </div>

                {/* Rating */}
                <div className="flex items-center mb-4">
                  <div className="flex items-center">
                    {[...Array(5)].map((_, i) => (
                      <Star
                        key={i}
                        className={`h-4 w-4 ${
                          i < Math.floor(parseFloat(guide.rating) || 0)
                            ? 'text-yellow-400'
                            : 'text-gray-300'
                        }`}
                        fill="currentColor"
                      />
                    ))}
                  </div>
                  <span className="ml-2 text-sm text-gray-600">
                    {parseFloat(guide.rating || '0').toFixed(1)} ({guide.total_reviews || 0} reviews)
                  </span>
                </div>

                {/* Stats */}
                <div className="grid grid-cols-2 gap-4 mb-4 text-sm">
                  <div className="flex items-center text-gray-600">
                    <Clock className="h-4 w-4 mr-1" />
                    <span>{guide.experience_years || 0} years exp</span>
                  </div>
                  <div className="flex items-center text-gray-600">
                    <Users className="h-4 w-4 mr-1" />
                    <span>{guide.total_reviews || 0} reviews</span>
                  </div>
                </div>

                {/* Specializations */}
                <div className="mb-4">
                  <div className="flex flex-wrap gap-1">
                    {(guide.specializations || []).slice(0, 3).map((spec, index) => (
                      <span
                        key={index}
                        className="px-2 py-1 bg-primary-100 text-primary-800 text-xs rounded-full"
                      >
                        {spec.charAt(0).toUpperCase() + spec.slice(1).replace('_', ' ')}
                      </span>
                    ))}
                    {(guide.specializations || []).length > 3 && (
                      <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded-full">
                        +{(guide.specializations || []).length - 3} more
                      </span>
                    )}
                  </div>
                </div>

                {/* Languages */}
                <div className="mb-4">
                  <p className="text-sm text-gray-600">
                    <strong>Languages:</strong> {(guide.languages || []).join(', ') || 'Not specified'}
                  </p>
                </div>

                {/* Phone */}
                <div className="mb-4">
                  <p className="text-sm text-gray-600">
                    <strong>Phone:</strong> {guide.phone || 'Not provided'}
                  </p>
                </div>

                {/* Action Button */}
                <Button className="w-full" size="sm">
                  View Profile
                </Button>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default GuidesPage
