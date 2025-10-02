// User Types
export interface User {
  id: number
  username: string
  email: string
  first_name: string
  last_name: string
  full_name: string
  phone?: string
  date_of_birth?: string
  role: 'trekker' | 'guide' | 'admin'
  is_verified: boolean
  is_active: boolean
  emergency_contact_name?: string
  emergency_contact_phone?: string
  emergency_contact_relation?: string
  profile?: UserProfile
  date_joined: string
  last_login?: string
}

export interface UserProfile {
  id: number
  bio?: string
  location?: string
  experience_level: 'beginner' | 'intermediate' | 'advanced' | 'expert'
  interests: string[]
  languages: string[]
  medical_conditions?: string[]
  dietary_restrictions?: string[]
  created_at: string
  updated_at: string
}

// Trek Types
export interface Trek {
  id: number
  name: string
  location: string
  state: string
  region: string
  latitude: number
  longitude: number
  altitude: number
  difficulty: 'beginner' | 'intermediate' | 'advanced' | 'expert'
  duration_days: number
  best_season: 'spring' | 'summer' | 'monsoon' | 'winter' | 'all_year'
  price_per_person: number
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

export interface TrekImage {
  id: number
  image: string
  caption?: string
  is_primary: boolean
  order: number
}

export interface TrekReview {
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

// Guide Types
export interface Guide {
  id: number
  user: number
  guide_name: string
  guide_username: string
  guide_email: string
  bio: string
  phone: string
  experience_years: number
  languages: string[]
  specializations: string[]
  certifications: string[]
  rating: number
  total_reviews: number
  completed_treks: number
  response_time_hours: number
  is_verified: boolean
  verification_status: 'pending' | 'under_review' | 'verified' | 'rejected'
  verification_notes?: string
  is_active: boolean
  availability: GuideAvailability[]
  reviews: GuideReview[]
  created_at: string
  updated_at: string
}

export interface GuideAvailability {
  id: number
  date: string
  is_available: boolean
  max_bookings: number
  current_bookings: number
  notes?: string
}

export interface GuideReview {
  id: number
  guide: number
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

// Booking Types
export interface Booking {
  id: number
  booking_id: string
  user: number
  user_name: string
  user_email: string
  trek: number
  trek_name: string
  guide: number
  guide_name: string
  booking_date: string
  trek_date: string
  group_size: number
  total_amount: number
  eco_discount: number
  final_amount: number
  status: 'pending' | 'confirmed' | 'cancelled' | 'completed'
  payment_status: 'pending' | 'paid' | 'failed' | 'refunded'
  payment_id?: string
  payment_method?: string
  payment_date?: string
  special_requests?: string
  emergency_contacts?: string
  cancellation_reason?: string
  cancellation_date?: string
  refund_amount?: number
  participants: BookingParticipant[]
  messages: BookingMessage[]
  created_at: string
  updated_at: string
}

export interface BookingParticipant {
  id: number
  name: string
  age: number
  phone: string
  email: string
  emergency_contact_name?: string
  emergency_contact_phone?: string
  medical_conditions?: string[]
  dietary_restrictions?: string[]
}

export interface BookingMessage {
  id: number
  sender: number
  sender_name: string
  sender_username: string
  message: string
  is_read: boolean
  created_at: string
}

// API Response Types
export interface ApiResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface ApiError {
  message: string
  details?: Record<string, string[]>
}

// Form Types
export interface LoginForm {
  username: string
  password: string
}

export interface RegisterForm {
  username: string
  email: string
  password: string
  password_confirm: string
  first_name: string
  last_name: string
  phone?: string
  date_of_birth?: string
  role: 'trekker' | 'guide'
}

export interface BookingForm {
  trek: number
  guide: number
  booking_date: string
  trek_date: string
  group_size: number
  special_requests?: string
  emergency_contacts?: string
  participants: Omit<BookingParticipant, 'id'>[]
}

// Filter Types
export interface TrekFilters {
  search?: string
  difficulty?: string
  state?: string
  min_price?: number
  max_price?: number
  min_duration?: number
  max_duration?: number
  min_altitude?: number
  max_altitude?: number
  best_season?: string
  min_rating?: number
  max_rating?: number
}

export interface GuideFilters {
  search?: string
  min_experience?: number
  max_experience?: number
  min_rating?: number
  languages?: string
  specializations?: string
}

// Payment Types
export interface Payment {
  id: string
  user: number
  booking: number
  gateway: number
  amount: number
  currency: string
  payment_method: string
  status: 'pending' | 'processing' | 'completed' | 'failed' | 'cancelled' | 'refunded' | 'partially_refunded'
  platform_commission: number
  net_amount: number
  gateway_payment_id?: string
  gateway_response?: any
  created_at: string
  paid_at?: string
  expires_at?: string
}

export interface Transaction {
  id: string
  payment: string
  transaction_type: 'payment' | 'refund' | 'commission' | 'payout'
  amount: number
  currency: string
  status: 'pending' | 'processing' | 'completed' | 'failed' | 'cancelled'
  description: string
  reference_id?: string
  gateway_transaction_id?: string
  gateway_response?: any
  created_at: string
  processed_at?: string
}

export interface Refund {
  id: string
  payment: string
  amount: number
  currency: string
  reason: string
  reason_description?: string
  status: 'pending' | 'processing' | 'completed' | 'failed' | 'cancelled'
  gateway_refund_id?: string
  gateway_response?: any
  processed_by?: number
  is_automatic: boolean
  created_at: string
  processed_at?: string
}

export interface PaymentMethod {
  id: string
  user: number
  method_type: 'upi' | 'card' | 'netbanking' | 'wallet'
  method_details: any
  is_primary: boolean
  is_active: boolean
  created_at: string
}

export interface PaymentSummary {
  total_payments: number
  total_amount: number
  successful_payments: number
  failed_payments: number
  pending_payments: number
  total_refunds: number
  refund_amount: number
  platform_commission: number
  net_revenue: number
}

export interface UpiPaymentData {
  success: boolean
  upi_link?: string
  payment_id: string
  amount: number
  currency: string
  expires_at?: string
  error?: string
}

export interface AvailablePaymentMethod {
  type: string
  name: string
  description: string
  icon: string
  is_primary: boolean
}
