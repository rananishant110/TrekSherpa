import React, { useState, useEffect } from 'react'
import { Leaf, Trash2, Award, TrendingUp, Users, Calendar, Star } from 'lucide-react'
import apiService from '../../services/api'
import Button from '../../components/ui/Button'
import Card from '../../components/ui/Card'
import { useAuth } from '../../contexts/AuthContext'

interface EcoActivity {
  id: number
  name: string
  description: string
  points_per_activity: number
  is_active: boolean
}

interface EcoReward {
  id: number
  name: string
  description: string
  points_required: number
  discount_percentage: number
  coupon_code: string
  is_active: boolean
}

interface UserEcoStats {
  user_id: number
  total_collections: number
  total_points: number
  total_weight_kg: number
  total_items: number
  recent_collections: any[]
}

interface GlobalEcoImpact {
  total_trash_collected_kg: number
  total_points_awarded: number
  total_collections: number
  last_updated: string
}

const EcoRewardsPage: React.FC = () => {
  const { user } = useAuth()
  const [activities, setActivities] = useState<EcoActivity[]>([])
  const [rewards, setRewards] = useState<EcoReward[]>([])
  const [userStats, setUserStats] = useState<UserEcoStats | null>(null)
  const [globalImpact, setGlobalImpact] = useState<GlobalEcoImpact | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showTrashCollection, setShowTrashCollection] = useState(false)

  useEffect(() => {
    fetchEcoData()
  }, [])

  const fetchEcoData = async () => {
    try {
      setLoading(true)
      const [activitiesRes, rewardsRes, userStatsRes, globalImpactRes] = await Promise.all([
        apiService.getEcoActivities(),
        apiService.getEcoRewards(),
        user ? apiService.getUserEcoStats() : Promise.resolve(null),
        apiService.getGlobalEcoImpact()
      ])
      
      console.log('Activities response:', activitiesRes)
      console.log('Rewards response:', rewardsRes)
      console.log('User stats response:', userStatsRes)
      console.log('Global impact response:', globalImpactRes)
      
      // Handle different response formats
      setActivities(Array.isArray(activitiesRes) ? activitiesRes : activitiesRes?.results || [])
      setRewards(Array.isArray(rewardsRes) ? rewardsRes : rewardsRes?.results || [])
      setUserStats(userStatsRes)
      setGlobalImpact(globalImpactRes)
    } catch (err: any) {
      setError('Failed to load eco-rewards data. Please try again.')
      console.error('Error fetching eco data:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleRedeemReward = async (rewardId: number) => {
    try {
      await apiService.redeemEcoReward(rewardId.toString())
      alert('Reward redeemed successfully!')
      fetchEcoData() // Refresh data
    } catch (err: any) {
      alert(err.response?.data?.error || 'Failed to redeem reward')
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading eco-rewards...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center mb-4">
            <Leaf className="h-12 w-12 text-green-500 mr-3" />
            <h1 className="text-4xl font-bold text-gray-900">Eco-Rewards</h1>
          </div>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Earn points by keeping the mountains clean and redeem them for amazing rewards!
          </p>
        </div>

        {/* Error State */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <p className="text-red-600">{error}</p>
            <Button
              onClick={fetchEcoData}
              className="mt-2"
              size="sm"
            >
              Try Again
            </Button>
          </div>
        )}

        {/* Global Impact Stats */}
        {globalImpact && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <Card className="text-center p-6">
              <Trash2 className="h-8 w-8 text-green-500 mx-auto mb-2" />
              <h3 className="text-2xl font-bold text-gray-900 mb-1">
                {globalImpact.total_trash_collected_kg.toFixed(1)} kg
              </h3>
              <p className="text-gray-600">Trash Collected</p>
            </Card>
            <Card className="text-center p-6">
              <Award className="h-8 w-8 text-blue-500 mx-auto mb-2" />
              <h3 className="text-2xl font-bold text-gray-900 mb-1">
                {globalImpact.total_points_awarded.toLocaleString()}
              </h3>
              <p className="text-gray-600">Points Awarded</p>
            </Card>
            <Card className="text-center p-6">
              <Users className="h-8 w-8 text-purple-500 mx-auto mb-2" />
              <h3 className="text-2xl font-bold text-gray-900 mb-1">
                {globalImpact.total_collections}
              </h3>
              <p className="text-gray-600">Collections Made</p>
            </Card>
          </div>
        )}

        {/* User Stats */}
        {user && userStats && (
          <Card className="mb-8 p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">Your Eco Impact</h2>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="text-center">
                <div className="text-3xl font-bold text-primary-600 mb-1">
                  {userStats.total_points}
                </div>
                <p className="text-gray-600">Total Points</p>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-green-600 mb-1">
                  {userStats.total_collections}
                </div>
                <p className="text-gray-600">Collections</p>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-blue-600 mb-1">
                  {userStats.total_weight_kg.toFixed(1)} kg
                </div>
                <p className="text-gray-600">Trash Collected</p>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-purple-600 mb-1">
                  {userStats.total_items}
                </div>
                <p className="text-gray-600">Items Collected</p>
              </div>
            </div>
          </Card>
        )}

        {/* Eco Activities */}
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Eco Activities</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {activities && Array.isArray(activities) ? activities.map((activity) => (
              <Card key={activity.id} className="p-6">
                <div className="flex items-start justify-between mb-4">
                  <Trash2 className="h-8 w-8 text-green-500" />
                  <span className="bg-green-100 text-green-800 px-2 py-1 rounded-full text-sm font-medium">
                    {activity.points_per_activity} points
                  </span>
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  {activity.name}
                </h3>
                <p className="text-gray-600 mb-4">
                  {activity.description}
                </p>
                <Button
                  onClick={() => setShowTrashCollection(true)}
                  className="w-full"
                  size="sm"
                >
                  Start Activity
                </Button>
              </Card>
            )) : (
              <div className="col-span-full text-center py-8">
                <p className="text-gray-500">No activities available</p>
              </div>
            )}
          </div>
        </div>

        {/* Rewards */}
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Available Rewards</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {rewards && Array.isArray(rewards) ? rewards.map((reward) => (
              <Card key={reward.id} className="p-6">
                <div className="flex items-start justify-between mb-4">
                  <Award className="h-8 w-8 text-yellow-500" />
                  <span className="bg-yellow-100 text-yellow-800 px-2 py-1 rounded-full text-sm font-medium">
                    {reward.points_required} points
                  </span>
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  {reward.name}
                </h3>
                <p className="text-gray-600 mb-4">
                  {reward.description}
                </p>
                {reward.discount_percentage && (
                  <p className="text-green-600 font-medium mb-4">
                    {reward.discount_percentage}% discount
                  </p>
                )}
                <Button
                  onClick={() => handleRedeemReward(reward.id)}
                  className="w-full"
                  size="sm"
                  disabled={!user || (userStats && userStats.total_points < reward.points_required)}
                >
                  {!user 
                    ? 'Login to Redeem' 
                    : userStats && userStats.total_points < reward.points_required
                    ? 'Insufficient Points'
                    : 'Redeem Reward'
                  }
                </Button>
              </Card>
            )) : (
              <div className="col-span-full text-center py-8">
                <p className="text-gray-500">No rewards available</p>
              </div>
            )}
          </div>
        </div>

        {/* Call to Action */}
        <Card className="text-center p-8 bg-gradient-to-r from-green-50 to-blue-50">
          <Leaf className="h-16 w-16 text-green-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 mb-2">
            Ready to Make a Difference?
          </h2>
          <p className="text-gray-600 mb-6 max-w-2xl mx-auto">
            Join our eco-friendly community and start earning points by keeping the mountains clean. 
            Every small action counts towards a cleaner, greener future!
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button
              onClick={() => setShowTrashCollection(true)}
              size="lg"
            >
              Submit Trash Collection
            </Button>
            <Button
              variant="outline"
              onClick={() => window.location.href = '/treks'}
              size="lg"
            >
              Book Your Next Trek
            </Button>
          </div>
        </Card>
      </div>
    </div>
  )
}

export default EcoRewardsPage
