import { Routes, Route } from 'react-router-dom'
import { AuthProvider } from './contexts/AuthContext'
import Layout from './components/common/Layout'
import HomeRoute from './components/common/HomeRoute'
import ProtectedRoute from './components/common/ProtectedRoute'
import DashboardPage from './pages/DashboardPage'
import TreksPage from './pages/treks/TreksPage'
import TrekDetailPage from './pages/treks/TrekDetailPage'
import GuidesPage from './pages/guides/GuidesPage'
import LoginPage from './pages/auth/LoginPage'
import RegisterPage from './pages/auth/RegisterPage'
import ProfilePage from './pages/ProfilePage'
import BookingsPage from './pages/bookings/BookingsPage'
import EcoRewardsPage from './pages/eco-rewards/EcoRewardsPage'
import PaymentPage from './pages/payment/PaymentPage'
import PaymentsPage from './pages/payment/PaymentsPage'
import NotFoundPage from './pages/NotFoundPage'

function App() {
  return (
    <AuthProvider>
      <div className="min-h-screen bg-gray-50">
        <Routes>
          <Route path="/" element={<Layout />}>
            <Route index element={<HomeRoute />} />
            <Route path="dashboard" element={
              <ProtectedRoute>
                <DashboardPage />
              </ProtectedRoute>
            } />
            <Route path="treks" element={<TreksPage />} />
            <Route path="treks/:id" element={<TrekDetailPage />} />
            <Route path="guides" element={<GuidesPage />} />
            <Route path="login" element={
              <ProtectedRoute requireAuth={false}>
                <LoginPage />
              </ProtectedRoute>
            } />
            <Route path="register" element={
              <ProtectedRoute requireAuth={false}>
                <RegisterPage />
              </ProtectedRoute>
            } />
            <Route path="profile" element={
              <ProtectedRoute>
                <ProfilePage />
              </ProtectedRoute>
            } />
            <Route path="bookings" element={
              <ProtectedRoute>
                <BookingsPage />
              </ProtectedRoute>
            } />
            <Route path="eco-rewards" element={
              <ProtectedRoute>
                <EcoRewardsPage />
              </ProtectedRoute>
            } />
            <Route path="payment/:bookingId" element={
              <ProtectedRoute>
                <PaymentPage />
              </ProtectedRoute>
            } />
            <Route path="payments" element={
              <ProtectedRoute>
                <PaymentsPage />
              </ProtectedRoute>
            } />
            <Route path="*" element={<NotFoundPage />} />
          </Route>
        </Routes>
      </div>
    </AuthProvider>
  )
}

export default App
