import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import { 
  MapPin, 
  TrendingUp, 
  Users, 
  Calendar, 
  AlertTriangle,
  Activity,
  MessageSquare,
  Bell,
  Search,
  Filter,
  ExternalLink
} from 'lucide-react';

const DashboardPage = () => {
  const { user } = useAuth();
  const [selectedTimeRange, setSelectedTimeRange] = useState('7d');
  
  // Mock data for demonstration
  const stats = [
    {
      title: 'City Insights',
      value: '1,247',
      change: '+12%',
      changeType: 'positive',
      icon: <TrendingUp className="w-6 h-6" />,
      color: 'primary'
    },
    {
      title: 'Active Events',
      value: '23',
      change: '+5%',
      changeType: 'positive',
      icon: <Calendar className="w-6 h-6" />,
      color: 'secondary'
    },
    {
      title: 'Community Updates',
      value: '89',
      change: '-2%',
      changeType: 'negative',
      icon: <Users className="w-6 h-6" />,
      color: 'accent'
    },
    {
      title: 'Alerts',
      value: '4',
      change: '0%',
      changeType: 'neutral',
      icon: <AlertTriangle className="w-6 h-6" />,
      color: 'red'
    }
  ];

  const recentActivities = [
    {
      id: 1,
      type: 'event',
      title: 'New Cultural Festival Announced',
      description: 'Downtown Arts District - This Weekend',
      timestamp: '2 hours ago',
      priority: 'high'
    },
    {
      id: 2,
      type: 'traffic',
      title: 'Traffic Alert: Main Street',
      description: 'Heavy congestion expected until 6 PM',
      timestamp: '4 hours ago',
      priority: 'medium'
    },
    {
      id: 3,
      type: 'weather',
      title: 'Weather Update',
      description: 'Clear skies, perfect for outdoor activities',
      timestamp: '6 hours ago',
      priority: 'low'
    },
    {
      id: 4,
      type: 'community',
      title: 'Community Meeting',
      description: 'Neighborhood development discussion tomorrow',
      timestamp: '1 day ago',
      priority: 'medium'
    }
  ];

  const quickActions = [
    {
      title: 'Find Events',
      description: 'Discover local events and activities',
      icon: <Calendar className="w-5 h-5" />,
      action: () => console.log('Find events')
    },
    {
      title: 'Report Issue',
      description: 'Report city infrastructure issues',
      icon: <AlertTriangle className="w-5 h-5" />,
      action: () => console.log('Report issue')
    },
    {
      title: 'Transit Info',
      description: 'Get real-time transit updates',
      icon: <MapPin className="w-5 h-5" />,
      action: () => console.log('Transit info')
    },
    {
      title: 'Community Chat',
      description: 'Connect with your neighbors',
      icon: <MessageSquare className="w-5 h-5" />,
      action: () => console.log('Community chat')
    }
  ];

  const getColorClasses = (color) => {
    const colors = {
      primary: 'bg-primary-50 text-primary-600 border-primary-200',
      secondary: 'bg-secondary-50 text-secondary-600 border-secondary-200',
      accent: 'bg-accent-50 text-accent-600 border-accent-200',
      red: 'bg-red-50 text-red-600 border-red-200'
    };
    return colors[color] || colors.primary;
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high': return 'border-l-red-500 bg-red-50';
      case 'medium': return 'border-l-amber-500 bg-amber-50';
      case 'low': return 'border-l-green-500 bg-green-50';
      default: return 'border-l-gray-500 bg-gray-50';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-heading font-bold text-gray-900">
            Welcome back, {user?.displayName || user?.email?.split('@')[0] || 'User'}! 👋
          </h1>
          <p className="text-gray-600 mt-2">
            Here's what's happening in your city today
          </p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {stats.map((stat, index) => (
            <Card key={index} hover className="text-center">
              <div className={`w-12 h-12 rounded-xl flex items-center justify-center mx-auto mb-4 border ${getColorClasses(stat.color)}`}>
                {stat.icon}
              </div>
              <h3 className="text-2xl font-bold text-gray-900 mb-1">{stat.value}</h3>
              <p className="text-sm font-medium text-gray-600 mb-2">{stat.title}</p>
              <div className={`text-xs font-medium ${
                stat.changeType === 'positive' ? 'text-green-600' :
                stat.changeType === 'negative' ? 'text-red-600' : 'text-gray-500'
              }`}>
                {stat.change} from last week
              </div>
            </Card>
          ))}
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* AI Insights */}
            <Card>
              <Card.Header>
                <div className="flex items-center justify-between">
                  <Card.Title className="flex items-center space-x-2">
                    <Activity className="w-5 h-5 text-primary-600" />
                    <span>AI Insights</span>
                  </Card.Title>
                  <div className="flex space-x-2">
                    {['1d', '7d', '30d'].map((range) => (
                      <button
                        key={range}
                        onClick={() => setSelectedTimeRange(range)}
                        className={`px-3 py-1 text-xs font-medium rounded-md transition-colors ${
                          selectedTimeRange === range
                            ? 'bg-primary-100 text-primary-700'
                            : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100'
                        }`}
                      >
                        {range}
                      </button>
                    ))}
                  </div>
                </div>
              </Card.Header>
              <Card.Content>
                <div className="space-y-4">
                  <div className="bg-gradient-to-r from-primary-50 to-secondary-50 rounded-lg p-4 border border-primary-100">
                    <h4 className="font-semibold text-gray-900 mb-2">🎯 Personalized Recommendation</h4>
                    <p className="text-gray-700 text-sm">
                      Based on your interests in technology and outdoor activities, there's a Tech & Nature expo 
                      happening this weekend at Central Park. Perfect weather expected!
                    </p>
                    <Button variant="outline" size="small" className="mt-3">
                      View Details
                      <ExternalLink className="w-3 h-3 ml-1" />
                    </Button>
                  </div>
                  
                  <div className="bg-amber-50 rounded-lg p-4 border border-amber-200">
                    <h4 className="font-semibold text-gray-900 mb-2">⚠️ Traffic Insight</h4>
                    <p className="text-gray-700 text-sm">
                      Your usual route to work will have 15 minutes extra delay tomorrow due to street maintenance. 
                      Consider taking the Metro Line 2 instead.
                    </p>
                  </div>
                  
                  <div className="bg-green-50 rounded-lg p-4 border border-green-200">
                    <h4 className="font-semibold text-gray-900 mb-2">💡 City Tip</h4>
                    <p className="text-gray-700 text-sm">
                      New bike lanes have been added to your neighborhood! They connect directly to the main 
                      business district and could save you 20 minutes on your commute.
                    </p>
                  </div>
                </div>
              </Card.Content>
            </Card>

            {/* Recent Activities */}
            <Card>
              <Card.Header>
                <div className="flex items-center justify-between">
                  <Card.Title className="flex items-center space-x-2">
                    <Bell className="w-5 h-5 text-secondary-600" />
                    <span>Recent Activities</span>
                  </Card.Title>
                  <Button variant="outline" size="small">
                    <Filter className="w-4 h-4 mr-1" />
                    Filter
                  </Button>
                </div>
              </Card.Header>
              <Card.Content>
                <div className="space-y-3">
                  {recentActivities.map((activity) => (
                    <div
                      key={activity.id}
                      className={`border-l-4 pl-4 py-3 rounded-r-lg ${getPriorityColor(activity.priority)}`}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <h4 className="font-medium text-gray-900 text-sm">{activity.title}</h4>
                          <p className="text-gray-600 text-xs mt-1">{activity.description}</p>
                        </div>
                        <span className="text-xs text-gray-500 ml-2">{activity.timestamp}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </Card.Content>
            </Card>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Search */}
            <Card>
              <Card.Content>
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                  <input
                    type="text"
                    placeholder="Search city services..."
                    className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                  />
                </div>
              </Card.Content>
            </Card>

            {/* Quick Actions */}
            <Card>
              <Card.Header>
                <Card.Title>Quick Actions</Card.Title>
              </Card.Header>
              <Card.Content>
                <div className="space-y-3">
                  {quickActions.map((action, index) => (
                    <button
                      key={index}
                      onClick={action.action}
                      className="w-full text-left p-3 rounded-lg border border-gray-200 hover:border-primary-300 hover:bg-primary-50 transition-colors group"
                    >
                      <div className="flex items-start space-x-3">
                        <div className="text-gray-600 group-hover:text-primary-600 transition-colors">
                          {action.icon}
                        </div>
                        <div className="flex-1 min-w-0">
                          <h4 className="text-sm font-medium text-gray-900 group-hover:text-primary-900">
                            {action.title}
                          </h4>
                          <p className="text-xs text-gray-600 mt-1">{action.description}</p>
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              </Card.Content>
            </Card>

            {/* Weather Widget */}
            <Card>
              <Card.Header>
                <Card.Title>Today's Weather</Card.Title>
              </Card.Header>
              <Card.Content>
                <div className="text-center">
                  <div className="text-3xl mb-2">☀️</div>
                  <div className="text-2xl font-bold text-gray-900">24°C</div>
                  <div className="text-sm text-gray-600">Sunny and Clear</div>
                  <div className="text-xs text-gray-500 mt-2">Perfect day for outdoor activities!</div>
                </div>
              </Card.Content>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage; 