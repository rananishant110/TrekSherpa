import React from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Mountain, Users, Shield, Star } from 'lucide-react'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'

const HomePage: React.FC = () => {
  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="gradient-bg py-20 lg:py-32">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-4xl mx-auto">
            <h1 className="text-4xl md:text-6xl font-bold text-gray-900 mb-6">
              Discover Amazing{' '}
              <span className="gradient-text">Treks in India</span>
            </h1>
            <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
              Connect with verified local trekking professionals and embark on 
              unforgettable adventures across India's most beautiful landscapes.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link to="/treks">
                <Button size="lg" className="flex items-center space-x-2">
                  <span>Explore Treks</span>
                  <ArrowRight className="h-5 w-5" />
                </Button>
              </Link>
              <Link to="/guides">
                <Button variant="outline" size="lg">
                  Find Guides
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="section bg-white">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Why Choose TrekSherpa?
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              We make trekking accessible, safe, and unforgettable with our 
              verified guides and comprehensive platform.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <Card className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-6">
                <Shield className="h-8 w-8 text-primary-600" />
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-4">
                Verified Guides
              </h3>
              <p className="text-gray-600">
                All our guides are thoroughly verified with proper certifications, 
                experience, and background checks for your safety.
              </p>
            </Card>

            <Card className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-6">
                <Mountain className="h-8 w-8 text-primary-600" />
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-4">
                Amazing Destinations
              </h3>
              <p className="text-gray-600">
                Discover treks across India's most beautiful landscapes - from 
                the Himalayas to the Western Ghats and beyond.
              </p>
            </Card>

            <Card className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-6">
                <Users className="h-8 w-8 text-primary-600" />
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-4">
                Community Reviews
              </h3>
              <p className="text-gray-600">
                Read authentic reviews from fellow trekkers and share your 
                own experiences to help others choose the perfect trek.
              </p>
            </Card>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="section bg-gray-50">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
            <div>
              <div className="text-3xl md:text-4xl font-bold text-primary-600 mb-2">
                500+
              </div>
              <div className="text-gray-600">Verified Treks</div>
            </div>
            <div>
              <div className="text-3xl md:text-4xl font-bold text-primary-600 mb-2">
                200+
              </div>
              <div className="text-gray-600">Expert Guides</div>
            </div>
            <div>
              <div className="text-3xl md:text-4xl font-bold text-primary-600 mb-2">
                10K+
              </div>
              <div className="text-gray-600">Happy Trekkers</div>
            </div>
            <div>
              <div className="text-3xl md:text-4xl font-bold text-primary-600 mb-2">
                4.8
              </div>
              <div className="text-gray-600 flex items-center justify-center space-x-1">
                <Star className="h-4 w-4 fill-current" />
                <span>Rating</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="section bg-primary-600">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
            Ready for Your Next Adventure?
          </h2>
          <p className="text-xl text-primary-100 mb-8 max-w-2xl mx-auto">
            Join thousands of adventurers who have discovered amazing treks 
            through TrekSherpa. Your next great adventure awaits!
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link to="/register">
              <Button variant="secondary" size="lg">
                Get Started Today
              </Button>
            </Link>
            <Link to="/treks">
              <Button variant="outline" size="lg" className="border-white text-white hover:bg-white hover:text-primary-600">
                Browse Treks
              </Button>
            </Link>
          </div>
        </div>
      </section>
    </div>
  )
}

export default HomePage
