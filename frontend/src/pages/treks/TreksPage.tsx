import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { MapPin, Clock, Users, Star, Mountain, Filter, Search } from 'lucide-react'
import apiService from '../../services/api'
import Button from '../../components/ui/Button'
import Input from '../../components/ui/Input'
import Card from '../../components/ui/Card'

interface Trek {
  id: number
  name: string
  location: string
  state: string
  region: string
  difficulty: string
  duration_days: number
  altitude: number
  price_per_person: string
  group_size_min: number
  group_size_max: number
  best_season: string
  primary_image?: string
  average_rating?: number
  total_reviews: number
  is_active: boolean
}

const TreksPage: React.FC = () => {
  const [treks, setTreks] = useState<Trek[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedDifficulty, setSelectedDifficulty] = useState('')
  const [selectedSeason, setSelectedSeason] = useState('')
  const [showFilters, setShowFilters] = useState(false)

  const difficultyOptions = [
    { value: '', label: 'All Levels' },
    { value: 'beginner', label: 'Beginner' },
    { value: 'intermediate', label: 'Intermediate' },
    { value: 'advanced', label: 'Advanced' },
    { value: 'expert', label: 'Expert' }
  ]

  const seasonOptions = [
    { value: '', label: 'All Seasons' },
    { value: 'spring', label: 'Spring' },
    { value: 'summer', label: 'Summer' },
    { value: 'monsoon', label: 'Monsoon' },
    { value: 'winter', label: 'Winter' },
    { value: 'all_year', label: 'All Year' }
  ]

  useEffect(() => {
    fetchTreks()
  }, [])

  const fetchTreks = async () => {
    try {
      setLoading(true)
      const response = await apiService.getTreks()
      setTreks(response.results || [])
    } catch (err: any) {
      setError('Failed to load treks. Please try again.')
      console.error('Error fetching treks:', err)
    } finally {
      setLoading(false)
    }
  }

  const filteredTreks = treks.filter(trek => {
    const matchesSearch = trek.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         trek.location.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesDifficulty = !selectedDifficulty || trek.difficulty === selectedDifficulty
    const matchesSeason = !selectedSeason || trek.best_season === selectedSeason
    
    return matchesSearch && matchesDifficulty && matchesSeason
  })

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

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading treks...</p>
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
            Discover Amazing Treks
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Explore the beautiful mountains of Himachal Pradesh with our curated selection of treks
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
                  placeholder="Search treks by name or location..."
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
                    Difficulty Level
                  </label>
                  <select
                    value={selectedDifficulty}
                    onChange={(e) => setSelectedDifficulty(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                  >
                    {difficultyOptions.map(option => (
                      <option key={option.value} value={option.value}>
                        {option.label}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Best Season
                  </label>
                  <select
                    value={selectedSeason}
                    onChange={(e) => setSelectedSeason(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                  >
                    {seasonOptions.map(option => (
                      <option key={option.value} value={option.value}>
                        {option.label}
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
            Showing {filteredTreks.length} of {treks.length} treks
          </p>
        </div>

        {/* Error State */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <p className="text-red-600">{error}</p>
            <Button
              onClick={fetchTreks}
              className="mt-2"
              size="sm"
            >
              Try Again
            </Button>
          </div>
        )}

        {/* Treks Grid */}
        {filteredTreks.length === 0 ? (
          <div className="text-center py-12">
            <Mountain className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No treks found</h3>
            <p className="text-gray-600 mb-4">
              Try adjusting your search criteria or filters
            </p>
            <Button
              onClick={() => {
                setSearchTerm('')
                setSelectedDifficulty('')
                setSelectedSeason('')
              }}
              variant="outline"
            >
              Clear Filters
            </Button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredTreks.map((trek) => (
              <Card key={trek.id} className="overflow-hidden hover:shadow-lg transition-shadow">
                <Link to={`/treks/${trek.id}`}>
                  {/* Trek Image */}
                  <div className="h-48 overflow-hidden">
                    {trek.primary_image ? (
                      <img
                        src={trek.primary_image}
                        alt={trek.name}
                        className="w-full h-full object-cover hover:scale-105 transition-transform duration-200"
                        loading="lazy"
                      />
                    ) : (
                      <div className="h-full bg-gradient-to-br from-primary-400 to-primary-600 flex items-center justify-center">
                        <Mountain className="h-16 w-16 text-white" />
                      </div>
                    )}
                  </div>
                  
                  <div className="p-6">
                    {/* Title and Difficulty */}
                    <div className="flex justify-between items-start mb-3">
                      <h3 className="text-xl font-semibold text-gray-900 line-clamp-2">
                        {trek.name}
                      </h3>
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getDifficultyColor(trek.difficulty)}`}>
                        {getDifficultyLabel(trek.difficulty)}
                      </span>
                    </div>

                    {/* Location */}
                    <div className="flex items-center text-gray-600 mb-3">
                      <MapPin className="h-4 w-4 mr-1" />
                      <span className="text-sm">{trek.location}</span>
                    </div>

                    {/* Details */}
                    <div className="space-y-2 mb-4">
                      <div className="flex items-center text-gray-600">
                        <Clock className="h-4 w-4 mr-2" />
                        <span className="text-sm">{trek.duration_days} days</span>
                      </div>
                      <div className="flex items-center text-gray-600">
                        <Mountain className="h-4 w-4 mr-2" />
                        <span className="text-sm">{trek.altitude}m altitude</span>
                      </div>
                      <div className="flex items-center text-gray-600">
                        <Users className="h-4 w-4 mr-2" />
                        <span className="text-sm">{trek.group_size_min}-{trek.group_size_max} people</span>
                      </div>
                    </div>

                    {/* Rating */}
                    {trek.average_rating && (
                      <div className="flex items-center mb-4">
                        <div className="flex items-center">
                          {[...Array(5)].map((_, i) => (
                            <Star
                              key={i}
                              className={`h-4 w-4 ${
                                i < Math.floor(trek.average_rating!)
                                  ? 'text-yellow-400'
                                  : 'text-gray-300'
                              }`}
                              fill="currentColor"
                            />
                          ))}
                        </div>
                        <span className="ml-2 text-sm text-gray-600">
                          {trek.average_rating.toFixed(1)} ({trek.total_reviews} reviews)
                        </span>
                      </div>
                    )}

                    {/* Price */}
                    <div className="flex justify-between items-center">
                      <div>
                        <span className="text-2xl font-bold text-primary-600">
                          ₹{parseInt(trek.price_per_person).toLocaleString()}
                        </span>
                        <span className="text-gray-600 text-sm"> per person</span>
                      </div>
                      <Button size="sm">
                        View Details
                      </Button>
                    </div>
                  </div>
                </Link>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default TreksPage
