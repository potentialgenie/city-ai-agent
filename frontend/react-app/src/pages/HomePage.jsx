import React from 'react';
import { Link } from 'react-router-dom';
import Button from '../components/ui/Button';
import Card from '../components/ui/Card';
import { 
  Zap, 
  MapPin, 
  Brain, 
  Shield, 
  Smartphone, 
  TrendingUp,
  ArrowRight,
  CheckCircle
} from 'lucide-react';

const HomePage = () => {
  const features = [
    {
      icon: <Brain className="w-6 h-6" />,
      title: 'AI-Powered Insights',
      description: 'Get intelligent recommendations and insights about your city using advanced AI technology.',
    },
    {
      icon: <MapPin className="w-6 h-6" />,
      title: 'Real-time City Data',
      description: 'Access live information about traffic, events, weather, and city services in real-time.',
    },
    {
      icon: <TrendingUp className="w-6 h-6" />,
      title: 'Predictive Analytics',
      description: 'Anticipate city trends and patterns to make informed decisions about your daily life.',
    },
    {
      icon: <Shield className="w-6 h-6" />,
      title: 'Secure & Private',
      description: 'Your data is protected with enterprise-grade security and privacy measures.',
    },
    {
      icon: <Smartphone className="w-6 h-6" />,
      title: 'Mobile-First Design',
      description: 'Access your urban insights anywhere with our responsive, mobile-optimized interface.',
    },
    {
      icon: <Zap className="w-6 h-6" />,
      title: 'Lightning Fast',
      description: 'Get instant responses and real-time updates with our optimized performance.',
    },
  ];

  const benefits = [
    'Smart city navigation and route optimization',
    'Personalized recommendations based on your interests',
    'Real-time alerts for incidents and events',
    'Community insights and local trends',
    'Integration with city services and utilities',
  ];

  return (
    <div className="min-h-screen bg-white">
      {/* Hero Section */}
      <section className="relative bg-gradient-to-br from-primary-50 via-white to-secondary-50 overflow-hidden">
        <div className="absolute inset-0 bg-grid-gray-900/[0.04] bg-grid-16"></div>
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24 lg:py-32">
          <div className="text-center">
            {/* Logo */}
            <div className="flex justify-center mb-8">
              <div className="w-20 h-20 gradient-bg rounded-3xl flex items-center justify-center shadow-strong">
                <Zap className="w-10 h-10 text-white" />
              </div>
            </div>

            {/* Headline */}
            <h1 className="text-4xl md:text-6xl font-heading font-bold text-gray-900 mb-6">
              Your{' '}
              <span className="gradient-text">Intelligent</span>
              <br />
              City Companion
            </h1>

            <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto leading-relaxed">
              UrbanPulse AI transforms how you interact with your city. Get personalized insights, 
              real-time updates, and intelligent recommendations powered by advanced AI technology.
            </p>

            {/* CTA Buttons */}
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link to="/signup">
                <Button size="large" icon={<ArrowRight className="w-4 h-4" />}>
                  Get Started Free
                </Button>
              </Link>
              <Link to="/login">
                <Button variant="secondary" size="large">
                  Sign In
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-24 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-heading font-bold text-gray-900 mb-4">
              Powerful Features for Smart Living
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Discover how UrbanPulse AI makes city life more intelligent, efficient, and enjoyable.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <Card key={index} hover className="text-center">
                <div className="w-12 h-12 gradient-bg rounded-xl flex items-center justify-center mx-auto mb-4 text-white">
                  {feature.icon}
                </div>
                <Card.Title className="mb-2">{feature.title}</Card.Title>
                <Card.Description>{feature.description}</Card.Description>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Benefits Section */}
      <section className="py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            <div>
              <h2 className="text-3xl md:text-4xl font-heading font-bold text-gray-900 mb-6">
                Transform Your City Experience
              </h2>
              <p className="text-lg text-gray-600 mb-8">
                Join thousands of users who are already experiencing the future of urban living 
                with UrbanPulse AI. Our platform provides everything you need to navigate and 
                understand your city like never before.
              </p>

              <div className="space-y-4">
                {benefits.map((benefit, index) => (
                  <div key={index} className="flex items-start space-x-3">
                    <CheckCircle className="w-5 h-5 text-green-500 mt-0.5 flex-shrink-0" />
                    <span className="text-gray-700">{benefit}</span>
                  </div>
                ))}
              </div>

              <div className="mt-8">
                <Link to="/signup">
                  <Button size="large" icon={<ArrowRight className="w-4 h-4" />}>
                    Start Your Journey
                  </Button>
                </Link>
              </div>
            </div>

            <div className="relative">
              <div className="aspect-square bg-gradient-to-br from-primary-100 to-secondary-100 rounded-3xl shadow-strong"></div>
              <div className="absolute inset-0 bg-gradient-to-br from-primary-500/10 to-secondary-500/10 rounded-3xl flex items-center justify-center">
                <div className="text-center">
                  <div className="w-24 h-24 gradient-bg rounded-3xl flex items-center justify-center mx-auto mb-4 shadow-strong">
                    <Zap className="w-12 h-12 text-white" />
                  </div>
                  <h3 className="text-2xl font-heading font-bold gradient-text">
                    UrbanPulse AI
                  </h3>
                  <p className="text-gray-600 mt-2">Your Smart City Assistant</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 gradient-bg">
        <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl md:text-4xl font-heading font-bold text-white mb-6">
            Ready to Experience Smart City Living?
          </h2>
          <p className="text-xl text-white/90 mb-8">
            Join our community and start getting intelligent insights about your city today.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link to="/signup">
              <Button 
                variant="secondary" 
                size="large"
                className="bg-white text-primary-600 hover:bg-gray-50"
                icon={<ArrowRight className="w-4 h-4" />}
              >
                Get Started Now
              </Button>
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
};

export default HomePage; 