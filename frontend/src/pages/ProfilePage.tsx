import React, { useState, useEffect } from 'react'
import { User, Settings, Shield, Activity, Camera, Phone, Mail, MapPin, Calendar, Users, CheckCircle, XCircle, AlertCircle } from 'lucide-react'
import { useAuth } from '../contexts/AuthContext'
import apiService from '../services/api'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import Input from '../components/ui/Input'
import DocumentUpload from '../components/ui/DocumentUpload'
import ProfileEditForm from '../components/profile/ProfileEditForm'

interface UserProfile {
  id: number
  username: string
  email: string
  first_name: string
  last_name: string
  phone: string
  role: string
  profile_picture: string
  date_of_birth: string
  is_verified: boolean
  emergency_contact_name: string
  emergency_contact_phone: string
  emergency_contact_relation: string
  profile_completion: number
  verification_status: {
    email_verified: boolean
    phone_verified: boolean
    documents_verified: boolean
  }
}

interface UserProfileDetail {
  bio: string
  location: string
  interests: string[]
  experience_level: string
  languages: string[]
  medical_conditions: string
  dietary_restrictions: string
}

const ProfilePage: React.FC = () => {
  const { user: authUser } = useAuth()
  const [activeTab, setActiveTab] = useState('overview')
  const [profile, setProfile] = useState<UserProfile | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [verificationCode, setVerificationCode] = useState('')
  const [showVerification, setShowVerification] = useState(false)
  const [verificationType, setVerificationType] = useState<'email' | 'phone'>('email')
  const [documents, setDocuments] = useState<any[]>([])
  const [showDocumentUpload, setShowDocumentUpload] = useState(false)
  const [editing, setEditing] = useState(false)
  const [profileDetail, setProfileDetail] = useState<UserProfileDetail | null>(null)
  const [saving, setSaving] = useState(false)
  const [preferences, setPreferences] = useState<any>(null)

  useEffect(() => {
    if (authUser) {
      fetchUserData()
    }
  }, [authUser])

  const fetchUserData = async () => {
    try {
      setLoading(true)
      const [profileData, profileDetailData, preferencesData] = await Promise.all([
        apiService.getCurrentUser(),
        apiService.getUserProfileDetail().catch(() => null),
        apiService.getUserPreferences().catch(() => null)
      ])
      setProfile(profileData)
      setProfileDetail(profileDetailData)
      setPreferences(preferencesData)
    } catch (err: any) {
      setError('Failed to load profile data')
      console.error('Error fetching profile:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleSendVerification = async (type: 'email' | 'phone') => {
    try {
      setVerificationType(type)
      if (type === 'email') {
        await apiService.sendEmailVerification(profile?.email)
      } else {
        await apiService.sendPhoneVerification(profile?.phone)
      }
      setShowVerification(true)
    } catch (err: any) {
      setError('Failed to send verification code')
      console.error('Error sending verification:', err)
    }
  }

  const handleVerifyCode = async () => {
    try {
      if (verificationType === 'email') {
        await apiService.verifyEmail(verificationCode)
      } else {
        await apiService.verifyPhone(verificationCode)
      }
      setShowVerification(false)
      setVerificationCode('')
      await fetchUserData() // Refresh profile data
    } catch (err: any) {
      setError('Invalid verification code')
      console.error('Error verifying code:', err)
    }
  }

  const handleDocumentUpload = async (file: File, documentType: string, documentName: string) => {
    try {
      const formData = new FormData()
      formData.append('document_file', file)
      formData.append('document_type', documentType)
      formData.append('document_name', documentName)
      
      const response = await apiService.uploadDocument(formData)
      setDocuments(prev => [...prev, response.document])
      setShowDocumentUpload(false)
    } catch (err: any) {
      throw new Error(err.message || 'Failed to upload document')
    }
  }

  const handleDocumentRemove = async (documentId: string) => {
    try {
      // TODO: Implement document removal API
      setDocuments(prev => prev.filter(doc => doc.id !== documentId))
    } catch (err: any) {
      setError('Failed to remove document')
      console.error('Error removing document:', err)
    }
  }

  const handleProfileSave = async (profileData: Partial<UserProfile>, profileDetailData: Partial<UserProfileDetail>) => {
    try {
      setSaving(true)
      setError('')
      
      // Update basic profile
      const updatedProfile = await apiService.updateProfile(profileData)
      setProfile(updatedProfile)
      
      // Update profile details
      if (profileDetailData) {
        const updatedProfileDetail = await apiService.updateUserProfileDetail(profileDetailData)
        setProfileDetail(updatedProfileDetail)
      }
      
      setEditing(false)
    } catch (err: any) {
      setError('Failed to save profile changes')
      console.error('Error saving profile:', err)
    } finally {
      setSaving(false)
    }
  }

  const handleProfileCancel = () => {
    setEditing(false)
    setError('')
  }

  const handlePreferenceChange = async (field: string, value: any) => {
    try {
      const updatedPreferences = await apiService.updateUserPreferences({ [field]: value })
      setPreferences(updatedPreferences)
    } catch (err: any) {
      setError('Failed to update preference')
      console.error('Error updating preference:', err)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading profile...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <Card className="max-w-md w-full text-center">
          <XCircle className="h-16 w-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Error</h2>
          <p className="text-gray-600 mb-6">{error}</p>
          <Button onClick={fetchUserData} className="w-full">
            Try Again
          </Button>
        </Card>
      </div>
    )
  }

  if (!profile) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <Card className="max-w-md w-full text-center">
          <AlertCircle className="h-16 w-16 text-yellow-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Profile Not Found</h2>
          <p className="text-gray-600 mb-6">Unable to load your profile information.</p>
          <Button onClick={fetchUserData} className="w-full">
            Try Again
          </Button>
        </Card>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-sm p-6 mb-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="relative">
                {profile.profile_picture ? (
                  <img
                    src={profile.profile_picture}
                    alt="Profile"
                    className="h-20 w-20 rounded-full object-cover"
                  />
                ) : (
                  <div className="h-20 w-20 rounded-full bg-primary-100 flex items-center justify-center">
                    <User className="h-10 w-10 text-primary-600" />
                  </div>
                )}
                <button className="absolute bottom-0 right-0 bg-primary-600 text-white rounded-full p-1 hover:bg-primary-700">
                  <Camera className="h-4 w-4" />
                </button>
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">
                  {profile.first_name} {profile.last_name}
                </h1>
                <p className="text-gray-600">@{profile.username}</p>
                <div className="flex items-center space-x-2 mt-1">
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                    profile.role === 'guide' ? 'bg-blue-100 text-blue-800' : 'bg-green-100 text-green-800'
                  }`}>
                    {profile.role.charAt(0).toUpperCase() + profile.role.slice(1)}
                  </span>
                  {profile.is_verified && (
                    <span className="flex items-center text-green-600 text-xs">
                      <CheckCircle className="h-3 w-3 mr-1" />
                      Verified
                    </span>
                  )}
                </div>
              </div>
            </div>
            <div className="text-right">
              <div className="text-sm text-gray-600 mb-2">Profile Completion</div>
              <div className="w-32 bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${profile.profile_completion}%` }}
                ></div>
              </div>
              <div className="text-sm text-gray-600 mt-1">{profile.profile_completion}%</div>
            </div>
          </div>
        </div>

        {/* Tabs */}
        <div className="bg-white rounded-lg shadow-sm mb-8">
          <div className="border-b border-gray-200">
            <nav className="flex space-x-8 px-6">
              {[
                { id: 'overview', label: 'Overview', icon: User },
                { id: 'verification', label: 'Verification', icon: Shield },
                { id: 'preferences', label: 'Preferences', icon: Settings },
                { id: 'activity', label: 'Activity', icon: Activity },
              ].map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center space-x-2 py-4 px-1 border-b-2 font-medium text-sm ${
                    activeTab === tab.id
                      ? 'border-primary-500 text-primary-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <tab.icon className="h-5 w-5" />
                  <span>{tab.label}</span>
                </button>
              ))}
            </nav>
          </div>

          <div className="p-6">
            {/* Overview Tab */}
            {activeTab === 'overview' && (
              <div className="space-y-6">
                {editing ? (
                  <ProfileEditForm
                    profile={profile}
                    profileDetail={profileDetail}
                    onSave={handleProfileSave}
                    onCancel={handleProfileCancel}
                    loading={saving}
                  />
                ) : (
                  <>
                    <div className="flex justify-end mb-4">
                      <Button
                        onClick={() => setEditing(true)}
                        variant="outline"
                        size="sm"
                      >
                        Edit Profile
                      </Button>
                    </div>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* Basic Information */}
                  <Card className="p-6">
                    <h3 className="text-lg font-semibold text-gray-900 mb-4">Basic Information</h3>
                    <div className="space-y-4">
                      <div className="flex items-center space-x-3">
                        <Mail className="h-5 w-5 text-gray-400" />
                        <div>
                          <div className="text-sm font-medium text-gray-900">{profile.email}</div>
                          <div className="text-sm text-gray-500">Email Address</div>
                        </div>
                        {profile.verification_status.email_verified ? (
                          <CheckCircle className="h-5 w-5 text-green-500" />
                        ) : (
                          <XCircle className="h-5 w-5 text-red-500" />
                        )}
                      </div>
                      <div className="flex items-center space-x-3">
                        <Phone className="h-5 w-5 text-gray-400" />
                        <div>
                          <div className="text-sm font-medium text-gray-900">{profile.phone || 'Not provided'}</div>
                          <div className="text-sm text-gray-500">Phone Number</div>
                        </div>
                        {profile.verification_status.phone_verified ? (
                          <CheckCircle className="h-5 w-5 text-green-500" />
                        ) : (
                          <XCircle className="h-5 w-5 text-red-500" />
                        )}
                      </div>
                      <div className="flex items-center space-x-3">
                        <Calendar className="h-5 w-5 text-gray-400" />
                        <div>
                          <div className="text-sm font-medium text-gray-900">
                            {profile.date_of_birth ? new Date(profile.date_of_birth).toLocaleDateString() : 'Not provided'}
                          </div>
                          <div className="text-sm text-gray-500">Date of Birth</div>
                        </div>
                      </div>
                    </div>
                  </Card>

                  {/* Emergency Contacts */}
                  <Card className="p-6">
                    <h3 className="text-lg font-semibold text-gray-900 mb-4">Emergency Contacts</h3>
                    <div className="space-y-4">
                      <div className="flex items-center space-x-3">
                        <Users className="h-5 w-5 text-gray-400" />
                        <div>
                          <div className="text-sm font-medium text-gray-900">
                            {profile.emergency_contact_name || 'Not provided'}
                          </div>
                          <div className="text-sm text-gray-500">Contact Name</div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-3">
                        <Phone className="h-5 w-5 text-gray-400" />
                        <div>
                          <div className="text-sm font-medium text-gray-900">
                            {profile.emergency_contact_phone || 'Not provided'}
                          </div>
                          <div className="text-sm text-gray-500">Contact Phone</div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-3">
                        <Users className="h-5 w-5 text-gray-400" />
                        <div>
                          <div className="text-sm font-medium text-gray-900">
                            {profile.emergency_contact_relation || 'Not provided'}
                          </div>
                          <div className="text-sm text-gray-500">Relationship</div>
                        </div>
                      </div>
                    </div>
                  </Card>
                </div>
                  </>
                )}
              </div>
            )}

            {/* Verification Tab */}
            {activeTab === 'verification' && (
              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  {/* Email Verification */}
                  <Card className="p-6">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-lg font-semibold text-gray-900">Email Verification</h3>
                      {profile.verification_status.email_verified ? (
                        <CheckCircle className="h-6 w-6 text-green-500" />
                      ) : (
                        <XCircle className="h-6 w-6 text-red-500" />
                      )}
                    </div>
                    <p className="text-sm text-gray-600 mb-4">
                      {profile.verification_status.email_verified 
                        ? 'Your email address is verified' 
                        : 'Verify your email address to secure your account'
                      }
                    </p>
                    {!profile.verification_status.email_verified && (
                      <Button
                        onClick={() => handleSendVerification('email')}
                        className="w-full"
                        size="sm"
                      >
                        Send Verification
                      </Button>
                    )}
                  </Card>

                  {/* Phone Verification */}
                  <Card className="p-6">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-lg font-semibold text-gray-900">Phone Verification</h3>
                      {profile.verification_status.phone_verified ? (
                        <CheckCircle className="h-6 w-6 text-green-500" />
                      ) : (
                        <XCircle className="h-6 w-6 text-red-500" />
                      )}
                    </div>
                    <p className="text-sm text-gray-600 mb-4">
                      {profile.verification_status.phone_verified 
                        ? 'Your phone number is verified' 
                        : 'Verify your phone number for better security'
                      }
                    </p>
                    {!profile.verification_status.phone_verified && (
                      <Button
                        onClick={() => handleSendVerification('phone')}
                        className="w-full"
                        size="sm"
                      >
                        Send Verification
                      </Button>
                    )}
                  </Card>

                  {/* Document Verification */}
                  <Card className="p-6">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-lg font-semibold text-gray-900">Document Verification</h3>
                      {profile.verification_status.documents_verified ? (
                        <CheckCircle className="h-6 w-6 text-green-500" />
                      ) : (
                        <XCircle className="h-6 w-6 text-red-500" />
                      )}
                    </div>
                    <p className="text-sm text-gray-600 mb-4">
                      {profile.verification_status.documents_verified 
                        ? 'Your documents are verified' 
                        : 'Upload documents for identity verification'
                      }
                    </p>
                    {!profile.verification_status.documents_verified && (
                      <Button
                        onClick={() => setShowDocumentUpload(true)}
                        className="w-full"
                        size="sm"
                        variant="outline"
                      >
                        Upload Documents
                      </Button>
                    )}
                  </Card>
                </div>
              </div>
            )}

            {/* Preferences Tab */}
            {activeTab === 'preferences' && (
              <div className="space-y-6">
                {preferences ? (
                  <>
                    <Card className="p-6">
                      <h3 className="text-lg font-semibold text-gray-900 mb-4">Notification Preferences</h3>
                      <div className="space-y-4">
                        <div className="flex items-center justify-between">
                          <div>
                            <div className="text-sm font-medium text-gray-900">Email Notifications</div>
                            <div className="text-sm text-gray-500">Receive notifications via email</div>
                          </div>
                          <input
                            type="checkbox"
                            checked={preferences.email_notifications}
                            onChange={(e) => handlePreferenceChange('email_notifications', e.target.checked)}
                            className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                          />
                        </div>
                        <div className="flex items-center justify-between">
                          <div>
                            <div className="text-sm font-medium text-gray-900">SMS Notifications</div>
                            <div className="text-sm text-gray-500">Receive notifications via SMS</div>
                          </div>
                          <input
                            type="checkbox"
                            checked={preferences.sms_notifications}
                            onChange={(e) => handlePreferenceChange('sms_notifications', e.target.checked)}
                            className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                          />
                        </div>
                        <div className="flex items-center justify-between">
                          <div>
                            <div className="text-sm font-medium text-gray-900">Push Notifications</div>
                            <div className="text-sm text-gray-500">Receive push notifications</div>
                          </div>
                          <input
                            type="checkbox"
                            checked={preferences.push_notifications}
                            onChange={(e) => handlePreferenceChange('push_notifications', e.target.checked)}
                            className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                          />
                        </div>
                        <div className="flex items-center justify-between">
                          <div>
                            <div className="text-sm font-medium text-gray-900">Marketing Emails</div>
                            <div className="text-sm text-gray-500">Receive marketing and promotional emails</div>
                          </div>
                          <input
                            type="checkbox"
                            checked={preferences.marketing_emails}
                            onChange={(e) => handlePreferenceChange('marketing_emails', e.target.checked)}
                            className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                          />
                        </div>
                      </div>
                    </Card>

                    <Card className="p-6">
                      <h3 className="text-lg font-semibold text-gray-900 mb-4">Privacy Settings</h3>
                      <div className="space-y-4">
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-2">Profile Visibility</label>
                          <select
                            value={preferences.profile_visibility}
                            onChange={(e) => handlePreferenceChange('profile_visibility', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                          >
                            <option value="public">Public</option>
                            <option value="private">Private</option>
                            <option value="friends">Friends Only</option>
                          </select>
                        </div>
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-2">Language</label>
                          <select
                            value={preferences.language}
                            onChange={(e) => handlePreferenceChange('language', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                          >
                            <option value="en">English</option>
                            <option value="hi">Hindi</option>
                            <option value="pa">Punjabi</option>
                          </select>
                        </div>
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-2">Timezone</label>
                          <select
                            value={preferences.timezone}
                            onChange={(e) => handlePreferenceChange('timezone', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                          >
                            <option value="UTC">UTC</option>
                            <option value="Asia/Kolkata">Asia/Kolkata</option>
                            <option value="America/New_York">America/New_York</option>
                          </select>
                        </div>
                      </div>
                    </Card>
                  </>
                ) : (
                  <Card className="p-6">
                    <h3 className="text-lg font-semibold text-gray-900 mb-4">Preferences</h3>
                    <div className="text-center py-8">
                      <Settings className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                      <p className="text-gray-600">Loading preferences...</p>
                    </div>
                  </Card>
                )}
              </div>
            )}

            {/* Activity Tab */}
            {activeTab === 'activity' && (
              <div className="space-y-6">
                <Card className="p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h3>
                  <div className="text-center py-8">
                    <Activity className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                    <p className="text-gray-600">Activity tracking coming soon...</p>
                  </div>
                </Card>
              </div>
            )}
          </div>
        </div>

        {/* Verification Modal */}
        {showVerification && (
          <div className="fixed inset-0 bg-gray-600 bg-opacity-50 flex items-center justify-center z-50">
            <Card className="max-w-md w-full mx-4">
              <div className="p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">
                  Verify {verificationType === 'email' ? 'Email' : 'Phone'}
                </h3>
                <p className="text-sm text-gray-600 mb-4">
                  Enter the verification code sent to your {verificationType === 'email' ? 'email' : 'phone'}
                </p>
                <Input
                  type="text"
                  placeholder="Enter verification code"
                  value={verificationCode}
                  onChange={(e) => setVerificationCode(e.target.value)}
                  className="mb-4"
                />
                <div className="flex space-x-3">
                  <Button
                    onClick={() => setShowVerification(false)}
                    variant="outline"
                    className="flex-1"
                  >
                    Cancel
                  </Button>
                  <Button
                    onClick={handleVerifyCode}
                    className="flex-1"
                    disabled={!verificationCode}
                  >
                    Verify
                  </Button>
                </div>
              </div>
            </Card>
          </div>
        )}

        {/* Document Upload Modal */}
        {showDocumentUpload && (
          <div className="fixed inset-0 bg-gray-600 bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
              <div className="p-6">
                <div className="flex items-center justify-between mb-6">
                  <h3 className="text-lg font-semibold text-gray-900">Upload Verification Documents</h3>
                  <button
                    onClick={() => setShowDocumentUpload(false)}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    <XCircle className="h-6 w-6" />
                  </button>
                </div>
                
                <DocumentUpload
                  onUpload={handleDocumentUpload}
                  onRemove={handleDocumentRemove}
                  documents={documents}
                  maxFileSize={10}
                  acceptedTypes={['.pdf', '.jpg', '.jpeg', '.png', '.doc', '.docx']}
                />
                
                <div className="mt-6 flex justify-end">
                  <Button
                    onClick={() => setShowDocumentUpload(false)}
                    variant="outline"
                  >
                    Close
                  </Button>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default ProfilePage
