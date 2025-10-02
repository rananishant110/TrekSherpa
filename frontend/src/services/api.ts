import axios, { AxiosInstance, AxiosResponse } from 'axios'
import { 
  User, 
  Trek, 
  Guide, 
  Booking, 
  ApiResponse, 
  LoginForm, 
  RegisterForm, 
  BookingForm,
  TrekFilters,
  GuideFilters 
} from '../types'

class ApiService {
  private api: AxiosInstance

  constructor() {
    this.api = axios.create({
      baseURL: 'http://localhost:8000/api',
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Request interceptor to add auth token
    this.api.interceptors.request.use((config) => {
      const token = localStorage.getItem('token')
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    })

    // Response interceptor to handle errors
    this.api.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          localStorage.removeItem('token')
          localStorage.removeItem('user')
          window.location.href = '/login'
        }
        return Promise.reject(error)
      }
    )
  }

  // Auth endpoints
  async login(credentials: LoginForm): Promise<{ access: string; refresh: string }> {
    const response = await this.api.post('/auth/token/', credentials)
    return response.data
  }

  async register(userData: RegisterForm): Promise<User> {
    const response = await this.api.post('/users/register/', userData)
    return response.data
  }

  async getCurrentUser(): Promise<User> {
    const response = await this.api.get('/users/profile/')
    return response.data
  }

  async updateProfile(userData: Partial<User>): Promise<User> {
    const response = await this.api.put('/users/update/', userData)
    return response.data
  }

  // Enhanced User Management endpoints
  async getUserProfileDetail(): Promise<any> {
    const response = await this.api.get('/users/profile/detail/')
    return response.data
  }

  async updateUserProfileDetail(profileData: any): Promise<any> {
    const response = await this.api.put('/users/profile/detail/', profileData)
    return response.data
  }

  async getUserPreferences(): Promise<any> {
    const response = await this.api.get('/users/preferences/')
    return response.data
  }

  async updateUserPreferences(preferences: any): Promise<any> {
    const response = await this.api.put('/users/preferences/', preferences)
    return response.data
  }

  // Verification endpoints
  async sendEmailVerification(email?: string): Promise<any> {
    const response = await this.api.post('/users/verify/email/send/', { email })
    return response.data
  }

  async verifyEmail(code: string): Promise<any> {
    const response = await this.api.post('/users/verify/email/confirm/', { code })
    return response.data
  }

  async sendPhoneVerification(phone?: string): Promise<any> {
    const response = await this.api.post('/users/verify/phone/send/', { phone })
    return response.data
  }

  async verifyPhone(code: string): Promise<any> {
    const response = await this.api.post('/users/verify/phone/confirm/', { code })
    return response.data
  }

  async uploadDocument(documentData: FormData): Promise<any> {
    const response = await this.api.post('/users/verify/documents/upload/', documentData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  }

  async getVerificationStatus(): Promise<any> {
    const response = await this.api.get('/users/verify/status/')
    return response.data
  }

  // Dashboard and activity
  async getUserDashboard(): Promise<any> {
    const response = await this.api.get('/users/dashboard/')
    return response.data
  }

  async getUserActivity(): Promise<any> {
    const response = await this.api.get('/users/activity/')
    return response.data
  }

  async getUserStats(): Promise<any> {
    const response = await this.api.get('/users/stats/')
    return response.data
  }

  // Password management
  async changePassword(passwordData: { old_password: string; new_password: string; new_password_confirm: string }): Promise<any> {
    const response = await this.api.post('/users/change-password/', passwordData)
    return response.data
  }

  // Payment endpoints
  async createPayment(paymentData: { booking: number; amount: number; currency?: string; payment_method?: string }): Promise<any> {
    const response = await this.api.post('/payments/create/', paymentData)
    return response.data
  }

  async confirmUpiPayment(paymentId: string, upiTransactionId: string): Promise<any> {
    const response = await this.api.post('/payments/confirm-upi/', {
      payment_id: paymentId,
      upi_transaction_id: upiTransactionId
    })
    return response.data
  }

  async getPayments(status?: string, payment_method?: string): Promise<any> {
    const params: any = {}
    if (status) params.status = status
    if (payment_method) params.payment_method = payment_method
    
    const response = await this.api.get('/payments/list/', { params })
    return response.data
  }

  async getPayment(paymentId: string): Promise<any> {
    const response = await this.api.get(`/payments/${paymentId}/`)
    return response.data
  }

  async getPaymentStatus(paymentId: string): Promise<any> {
    const response = await this.api.get(`/payments/${paymentId}/status/`)
    return response.data
  }

  async createRefund(refundData: { payment: number; amount: number; reason: string; reason_description?: string }): Promise<any> {
    const response = await this.api.post('/payments/refunds/create/', refundData)
    return response.data
  }

  async getRefunds(): Promise<any> {
    const response = await this.api.get('/payments/refunds/list/')
    return response.data
  }

  async getTransactions(): Promise<any> {
    const response = await this.api.get('/payments/transactions/')
    return response.data
  }

  async getPaymentMethods(): Promise<any> {
    const response = await this.api.get('/payments/methods/')
    return response.data
  }

  async createPaymentMethod(methodData: any): Promise<any> {
    const response = await this.api.post('/payments/methods/', methodData)
    return response.data
  }

  async getPaymentSummary(): Promise<any> {
    const response = await this.api.get('/payments/summary/')
    return response.data
  }

  async getAvailablePaymentMethods(): Promise<any> {
    const response = await this.api.get('/payments/methods/available/')
    return response.data
  }

  // Guide payout endpoints
  async getGuidePayouts(): Promise<any> {
    const response = await this.api.get('/payments/guide/payouts/')
    return response.data
  }

  async getGuideEarnings(): Promise<any> {
    const response = await this.api.get('/payments/guide/earnings/')
    return response.data
  }

  // Trek endpoints
  async getTreks(filters?: TrekFilters): Promise<ApiResponse<Trek>> {
    const response = await this.api.get('/treks/', { params: filters })
    return response.data
  }

  async getTrek(id: number): Promise<Trek> {
    const response = await this.api.get(`/treks/${id}/`)
    return response.data
  }

  async getFeaturedTreks(): Promise<Trek[]> {
    const response = await this.api.get('/treks/featured/')
    return response.data
  }

  async getPopularDestinations(): Promise<Array<{ state: string; trek_count: number; avg_price: number }>> {
    const response = await this.api.get('/treks/destinations/popular/')
    return response.data
  }

  async getTrekStats(id: number): Promise<any> {
    const response = await this.api.get(`/treks/${id}/stats/`)
    return response.data
  }

  // Guide endpoints
  async getGuides(filters?: GuideFilters): Promise<ApiResponse<Guide>> {
    const response = await this.api.get('/guides/', { params: filters })
    return response.data
  }

  async getGuide(id: number): Promise<Guide> {
    const response = await this.api.get(`/guides/${id}/`)
    return response.data
  }

  async getTopGuides(): Promise<Guide[]> {
    const response = await this.api.get('/guides/top/')
    return response.data
  }

  async getGuideStats(id: number): Promise<any> {
    const response = await this.api.get(`/guides/${id}/stats/`)
    return response.data
  }

  async createGuideProfile(guideData: Partial<Guide>): Promise<Guide> {
    const response = await this.api.post('/guides/create/', guideData)
    return response.data
  }

  async updateGuideProfile(id: number, guideData: Partial<Guide>): Promise<Guide> {
    const response = await this.api.put(`/guides/${id}/update/`, guideData)
    return response.data
  }

  async getMyGuideProfile(): Promise<Guide> {
    const response = await this.api.get('/guides/my-profile/')
    return response.data
  }

  // Booking endpoints
  async getBookings(): Promise<ApiResponse<Booking>> {
    const response = await this.api.get('/bookings/')
    return response.data
  }

  async getBooking(id: number): Promise<Booking> {
    const response = await this.api.get(`/bookings/${id}/`)
    return response.data
  }

  async createBooking(bookingData: BookingForm): Promise<Booking> {
    const response = await this.api.post('/bookings/create/', bookingData)
    return response.data
  }

  async updateBooking(id: number, bookingData: Partial<Booking>): Promise<Booking> {
    const response = await this.api.put(`/bookings/${id}/update/`, bookingData)
    return response.data
  }

  async createBookingWithGuide(data: any): Promise<any> {
    const response = await this.api.post('/bookings/create-with-guide/', data)
    return response.data
  }

  async getAvailableGuides(trekId: string, trekDate?: string): Promise<any> {
    const params = { trek_id: trekId }
    if (trekDate) params.trek_date = trekDate
    const response = await this.api.get('/bookings/available-guides/', { params })
    return response.data
  }

  async cancelBooking(bookingId: string, reason?: string): Promise<any> {
    const response = await this.api.post(`/bookings/${bookingId}/cancel/`, { reason })
    return response.data
  }

  async getBookingStats(): Promise<any> {
    const response = await this.api.get('/bookings/stats/')
    return response.data
  }

  // Eco-rewards endpoints
  async getEcoActivities(): Promise<any> {
    const response = await this.api.get('/eco-rewards/activities/')
    return response.data
  }

  async getWasteItems(): Promise<any> {
    const response = await this.api.get('/eco-rewards/waste-items/')
    return response.data
  }

  async getEcoRewards(): Promise<any> {
    const response = await this.api.get('/eco-rewards/rewards/')
    return response.data
  }

  async submitTrashCollection(data: any): Promise<any> {
    const response = await this.api.post('/eco-rewards/trash-collection/submit/', data)
    return response.data
  }

  async getUserEcoStats(): Promise<any> {
    const response = await this.api.get('/eco-rewards/trash-collection/stats/')
    return response.data
  }

  async getGlobalEcoImpact(): Promise<any> {
    const response = await this.api.get('/eco-rewards/impact/')
    return response.data
  }

  async redeemEcoReward(rewardId: string): Promise<any> {
    const response = await this.api.post('/eco-rewards/rewards/redeem/', { reward_id: rewardId })
    return response.data
  }

  // Review endpoints
  async createTrekReview(trekId: number, reviewData: { rating: number; title: string; comment: string; trek_date: string }): Promise<any> {
    const response = await this.api.post(`/treks/${trekId}/reviews/`, reviewData)
    return response.data
  }

  async createGuideReview(guideId: number, reviewData: { rating: number; title: string; comment: string; trek_date: string }): Promise<any> {
    const response = await this.api.post(`/guides/${guideId}/reviews/`, reviewData)
    return response.data
  }

  // Health check
  async healthCheck(): Promise<any> {
    const response = await this.api.get('/health/')
    return response.data
  }
}

// Create and export a singleton instance
const apiService = new ApiService()
export default apiService
