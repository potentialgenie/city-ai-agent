import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import { 
  MessageSquare, 
  Send, 
  AlertTriangle,
  Clock,
  MapPin,
  Cloud,
  Car,
  Calendar,
  Zap,
  TrendingUp,
  Lightbulb,
  ArrowRight,
  Plus
} from 'lucide-react';
import toast from 'react-hot-toast';

const DashboardPage = () => {
  const { user, userProfile } = useAuth();
  const navigate = useNavigate();
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'bot',
      content: "Hi! I'm your UrbanPulse AI assistant. I can help you with city insights, event recommendations, traffic updates, and more. What would you like to know about your city today?",
      timestamp: new Date()
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [dailyInsights, setDailyInsights] = useState([]);
  const [insightsLoading, setInsightsLoading] = useState(true);
  const [alerts, setAlerts] = useState([]);
  const [alertsLoading, setAlertsLoading] = useState(true);

  // Fetch daily insights and alerts from API
  useEffect(() => {
    const fetchDailyInsights = async () => {
      if (!user?.uid) return;

      try {
        setInsightsLoading(true);
        const response = await fetch(`http://localhost:8000/api/v1/travel/plan?user_id=${user.uid}`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            user_id: user.uid,
            // Add any additional data you want to send
          })
        });
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        
        // Display only the overall_summary from the response
        if (data.overall_summary) {
          setDailyInsights([{
            icon: <Lightbulb className="w-5 h-5" />,
            title: "Your Daily Summary",
            description: data.overall_summary,
            type: "summary",
            timestamp: new Date().toISOString()
          }]);
        } else {
          // Fallback if no overall_summary
          setDailyInsights(getFallbackInsights());
        }
      } catch (error) {
        console.error('Error fetching daily insights:', error);
        // Fallback to static insights if API fails
        setDailyInsights(getFallbackInsights());
        toast.error('Failed to load insights. Showing default recommendations.');
      } finally {
        setInsightsLoading(false);
      }
    };

    const fetchAlerts = async () => {
      if (!user?.uid) return;

      try {
        setAlertsLoading(true);
        const response = await fetch(`http://localhost:8000/travel/notifications/${user.uid}`, {
          method: 'GET',
          headers: {
            'Content-Type': 'application/json',
          }
        });
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        
        // If API returns alerts, use them; otherwise use static alerts
        if (data && Array.isArray(data) && data.length > 0) {
          // Transform API alerts to match our format
          const transformedAlerts = data.map((alert, index) => ({
            id: index + 1,
            type: alert.type || 'general',
            icon: getAlertIcon(alert.type),
            title: alert.title || 'Alert',
            description: alert.description || alert.message || 'No description available',
            severity: alert.severity || 'medium',
            time: alert.timestamp ? new Date(alert.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : 'Just now'
          }));
          setAlerts(transformedAlerts);
        } else {
          // Use static alerts if API returns empty array or fails
          setAlerts(staticAlerts);
        }
      } catch (error) {
        console.error('Error fetching alerts:', error);
        // Fallback to static alerts if API fails
        setAlerts(staticAlerts);
      } finally {
        setAlertsLoading(false);
      }
    };

    fetchDailyInsights();
    fetchAlerts();
  }, [user?.uid]);

  // Helper function to get appropriate icon based on insight type
  const getInsightIcon = (type) => {
    switch (type?.toLowerCase()) {
      case 'traffic':
        return <Car className="w-5 h-5" />;
      case 'weather':
        return <Cloud className="w-5 h-5" />;
      case 'event':
        return <Calendar className="w-5 h-5" />;
      case 'location':
        return <MapPin className="w-5 h-5" />;
      case 'technology':
        return <Zap className="w-5 h-5" />;
      case 'fitness':
        return <TrendingUp className="w-5 h-5" />;
      default:
        return <Lightbulb className="w-5 h-5" />;
    }
  };

  // Helper function to get appropriate icon based on alert type
  const getAlertIcon = (type) => {
    switch (type?.toLowerCase()) {
      case 'traffic':
        return <Car className="w-5 h-5" />;
      case 'weather':
        return <Cloud className="w-5 h-5" />;
      case 'schedule':
        return <Clock className="w-5 h-5" />;
      case 'event':
        return <Calendar className="w-5 h-5" />;
      case 'location':
        return <MapPin className="w-5 h-5" />;
      case 'emergency':
        return <AlertTriangle className="w-5 h-5" />;
      default:
        return <AlertTriangle className="w-5 h-5" />;
    }
  };

  // Fallback insights if API fails
  const getFallbackInsights = () => {
    const interests = userProfile?.interests || [];
    const insights = [];
    
    if (interests.includes('technology')) {
      insights.push({
        icon: <Zap className="w-5 h-5" />,
        title: "Tech Meetup Tonight",
        description: "There's a blockchain workshop at Tech Hub Downtown at 7 PM. Perfect for your tech interests!",
        type: "event"
      });
    }
    
    if (interests.includes('food')) {
      insights.push({
        icon: <MapPin className="w-5 h-5" />,
        title: "New Food Festival",
        description: "International Food Festival starts this weekend at Central Park. Don't miss the opening ceremony!",
        type: "event"
      });
    }
    
    if (interests.includes('fitness')) {
      insights.push({
        icon: <TrendingUp className="w-5 h-5" />,
        title: "Perfect Weather for Outdoor Activities",
        description: "Clear skies and 22°C today. Great conditions for your morning run or cycling session!",
        type: "weather"
      });
    }
    
    return insights.length > 0 ? insights : [
      {
        icon: <Lightbulb className="w-5 h-5" />,
        title: "Discover Your City",
        description: "Based on your interests, we'll help you discover amazing events, places, and activities in your city.",
        type: "general"
      }
    ];
  };

  // Static alerts (fallback)
  const staticAlerts = [
    {
      id: 1,
      type: 'traffic',
      icon: <Car className="w-5 h-5" />,
      title: 'Traffic Alert: MG Road',
      description: 'Heavy congestion on MG Road due to ongoing metro construction. Consider taking Namma Metro to avoid 25-minute delays.',
      severity: 'high',
      time: '15 min ago'
    },
    {
      id: 2,
      type: 'weather',
      icon: <Cloud className="w-5 h-5" />,
      title: 'Weather Advisory',
      description: 'Light rain expected between 2-4 PM in Bangalore. Bring an umbrella if you\'re heading to Lalbagh or Cubbon Park.',
      severity: 'medium',
      time: '1 hour ago'
    },
    {
      id: 3,
      type: 'schedule',
      icon: <Clock className="w-5 h-5" />,
      title: 'Schedule Optimization',
      description: 'Leave 20 minutes early for your 3 PM meeting in Koramangala. Current traffic patterns suggest delays on Hosur Road.',
      severity: 'low',
      time: '2 hours ago'
    }
  ];

  const handleSendMessage = async () => {
    if (!inputMessage.trim()) return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: inputMessage,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      // Make API call to localhost:8000/api/v1/query
      const response = await fetch('http://localhost:8000/api/v1/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: inputMessage
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      
      const botResponse = {
        id: Date.now() + 1,
        type: 'bot',
        content: data.response || data.message || "I understand your query! Let me provide you with some insights about your city.",
        timestamp: new Date()
      };

      setMessages(prev => [...prev, botResponse]);
    } catch (error) {
      console.error('Error calling chatbot API:', error);
      
      // Fallback response if API fails
      const errorResponse = {
        id: Date.now() + 1,
        type: 'bot',
        content: "I'm having trouble connecting to the city data right now. Please try again in a moment, or ask me about general city information.",
        timestamp: new Date()
      };

      setMessages(prev => [...prev, errorResponse]);
      toast.error('Failed to get response. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high': return 'border-l-red-500 bg-red-50';
      case 'medium': return 'border-l-amber-500 bg-amber-50';
      case 'low': return 'border-l-green-500 bg-green-50';
      default: return 'border-l-gray-500 bg-gray-50';
    }
  };

  const getSeverityIcon = (severity) => {
    switch (severity) {
      case 'high': return '🔴';
      case 'medium': return '🟡';
      case 'low': return '🟢';
      default: return '⚪';
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-blue-50 animate-fade-in">
      {/* Left Content - Scrollable */}
      <div className="pr-[35%]">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Header */}
          <div className="mb-8 animate-slide-in">
            <div className="flex items-center justify-between">
              <div>
                <h1 className="text-3xl font-heading font-bold text-gray-900 transition-all duration-300 ease-out">
                  Good {new Date().getHours() < 12 ? 'morning' : new Date().getHours() < 17 ? 'afternoon' : 'evening'}, {user?.displayName || user?.email?.split('@')[0] || 'User'}! 👋
                </h1>
                <p className="text-gray-600 mt-2 transition-all duration-300 ease-out">
                  Here's what's happening in your city today
                </p>
              </div>
              <Button
                onClick={() => navigate('/create-event')}
                icon={<Plus className="w-4 h-4" />}
                className="bg-gradient-to-r from-primary-500 to-primary-600 hover:from-primary-600 hover:to-primary-700 text-white shadow-lg hover:scale-105 active:scale-95"
              >
                Create Event
              </Button>
            </div>
          </div>

          {/* Daily Insights Card */}
          <Card className="bg-gradient-to-br from-primary-50 to-secondary-50 border-primary-200 mb-6 animate-fade-in stagger-1" hover>
            <Card.Header>
              <Card.Title className="flex items-center space-x-2 text-primary-800">
                <Lightbulb className="w-5 h-5 transition-transform duration-300 ease-out group-hover:scale-110" />
                <span>Your Day at a Glance</span>
              </Card.Title>
            </Card.Header>
            <Card.Content>
              {insightsLoading ? (
                <div className="space-y-4">
                  {[1, 2, 3].map((index) => (
                    <div 
                      key={index}
                      className="flex items-start space-x-3 p-3 bg-white/60 rounded-lg border border-primary-100 animate-pulse"
                    >
                      <div className="w-5 h-5 bg-gray-300 rounded"></div>
                      <div className="flex-1 space-y-2">
                        <div className="h-4 bg-gray-300 rounded w-3/4"></div>
                        <div className="h-3 bg-gray-300 rounded w-1/2"></div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="space-y-4">
                  {dailyInsights.length > 0 ? (
                    dailyInsights.map((insight, index) => (
                      <div 
                        key={index} 
                        className="flex items-start space-x-3 p-3 bg-white/60 rounded-lg border border-primary-100 transition-all duration-300 ease-out hover:shadow-medium hover:scale-[1.02] hover:-translate-y-1"
                        style={{ animationDelay: `${index * 0.1}s` }}
                      >
                        <div className="text-primary-600 mt-0.5 transition-transform duration-300 ease-out group-hover:scale-110">
                          {insight.icon}
                        </div>
                        <div className="flex-1">
                          <h4 className="font-medium text-gray-900 text-sm transition-colors duration-300 ease-out">{insight.title}</h4>
                          <p className="text-gray-600 text-xs mt-1 transition-colors duration-300 ease-out">{insight.description}</p>
                        </div>
                      </div>
                    ))
                  ) : (
                    <div className="text-center py-8">
                      <Lightbulb className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                      <p className="text-gray-500 text-sm">No insights available right now. Check back later!</p>
                    </div>
                  )}
                </div>
              )}
            </Card.Content>
          </Card>

          {/* Smart Alerts Section */}
          <Card hover animate className="animate-fade-in stagger-2">
            <Card.Header>
              <Card.Title className="flex items-center space-x-2">
                <AlertTriangle className="w-5 h-5 text-accent-600 transition-transform duration-300 ease-out group-hover:scale-110" />
                <span>Smart Alerts & Recommendations</span>
              </Card.Title>
              <Card.Description>
                Personalized alerts based on your schedule and city conditions
              </Card.Description>
            </Card.Header>
            <Card.Content>
              {alertsLoading ? (
                <div className="space-y-4">
                  {[1, 2, 3].map((index) => (
                    <div 
                      key={index}
                      className="border-l-4 pl-4 py-3 rounded-r-lg border-l-gray-300 bg-gray-50 animate-pulse"
                    >
                      <div className="flex items-start space-x-3">
                        <div className="w-5 h-5 bg-gray-300 rounded"></div>
                        <div className="flex-1 space-y-2">
                          <div className="h-4 bg-gray-300 rounded w-3/4"></div>
                          <div className="h-3 bg-gray-300 rounded w-1/2"></div>
                          <div className="h-3 bg-gray-300 rounded w-1/4"></div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="space-y-4">
                  {alerts.length > 0 ? (
                    alerts.map((alert, index) => (
                      <div
                        key={alert.id}
                        className={`border-l-4 pl-4 py-3 rounded-r-lg ${getSeverityColor(alert.severity)} transition-all duration-300 ease-out hover:shadow-medium hover:scale-[1.02] hover:-translate-y-1`}
                        style={{ animationDelay: `${index * 0.1}s` }}
                      >
                        <div className="flex items-start justify-between">
                          <div className="flex items-start space-x-3">
                            <div className="text-gray-600 mt-0.5 transition-transform duration-300 ease-out group-hover:scale-110">
                              {alert.icon}
                            </div>
                            <div className="flex-1">
                              <div className="flex items-center space-x-2">
                                <h4 className="font-medium text-gray-900 text-sm transition-colors duration-300 ease-out">{alert.title}</h4>
                                <span className="text-xs transition-transform duration-300 ease-out group-hover:scale-110">{getSeverityIcon(alert.severity)}</span>
                              </div>
                              <p className="text-gray-600 text-xs mt-1 transition-colors duration-300 ease-out">{alert.description}</p>
                              <p className="text-gray-500 text-xs mt-2 transition-colors duration-300 ease-out">{alert.time}</p>
                            </div>
                          </div>
                          <Button variant="ghost" size="small" className="text-gray-400 hover:text-gray-600 transition-all duration-300 ease-out hover:scale-110 active:scale-95">
                            <ArrowRight className="w-3 h-3" />
                          </Button>
                        </div>
                      </div>
                    ))
                  ) : (
                    <div className="text-center py-8">
                      <AlertTriangle className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                      <p className="text-gray-500 text-sm">No alerts at the moment. Everything looks good!</p>
                    </div>
                  )}
                </div>
              )}
            </Card.Content>
          </Card>
        </div>
      </div>

      {/* Right Side - Fixed Chatbot */}
      <div className="fixed right-0 top-16 bottom-0 w-[35%] bg-gradient-to-b from-white/90 via-white/85 to-white/90 backdrop-blur-md border-l border-white/30 shadow-xl animate-slide-in">
        <div className="h-full flex flex-col">
          {/* Chatbot Header */}
          <div className="bg-gradient-to-r from-secondary-400/80 via-primary-500/70 to-secondary-400/80 backdrop-blur-md text-white p-4 border-b border-white/10 transition-all duration-300 ease-out">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-white/10 backdrop-blur-sm rounded-full flex items-center justify-center border border-white/20 transition-all duration-300 ease-out hover:scale-110">
                <MessageSquare className="w-5 h-5 transition-transform duration-300 ease-out group-hover:scale-110" />
              </div>
              <div>
                <h3 className="font-semibold text-lg transition-all duration-300 ease-out">UrbanPulse AI Assistant</h3>
                <p className="text-white/70 text-sm transition-all duration-300 ease-out">Ask me anything about your city</p>
              </div>
            </div>
          </div>
          
          {/* Messages Container */}
          <div className="flex-1 overflow-y-auto p-4 bg-gradient-to-b from-gray-50/80 via-gray-50/60 to-gray-50/80 backdrop-blur-sm space-y-4">
            {messages.map((message, index) => (
              <div
                key={message.id}
                className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'} animate-scale-in`}
                style={{ animationDelay: `${index * 0.1}s` }}
              >
                <div
                  className={`max-w-[80%] px-4 py-3 rounded-2xl backdrop-blur-sm transition-all duration-300 ease-out hover:scale-105 ${
                    message.type === 'user'
                      ? 'bg-gradient-to-r from-primary-400/90 to-primary-500/90 text-white shadow-lg border border-primary-300/20'
                      : 'bg-white/80 text-gray-800 border border-white/40 shadow-sm backdrop-blur-sm'
                  }`}
                >
                  <p className="text-sm leading-relaxed">{message.content}</p>
                  <p className="text-xs opacity-70 mt-2 text-right transition-all duration-300 ease-out">
                    {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </p>
                </div>
              </div>
            ))}
            {isLoading && (
              <div className="flex justify-start animate-scale-in">
                <div className="bg-white/90 text-gray-800 border border-white/50 px-4 py-3 rounded-2xl shadow-sm backdrop-blur-sm transition-all duration-300 ease-out">
                  <div className="flex space-x-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Input Area */}
          <div className="p-4 bg-gradient-to-t from-white/95 via-white/90 to-white/95 backdrop-blur-sm border-t border-white/20 transition-all duration-300 ease-out">
            <div className="flex space-x-3">
              <input
                type="text"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Ask about events, traffic, weather..."
                className="flex-1 px-4 py-3 border border-white/50 rounded-full focus:ring-2 focus:ring-primary-500/50 focus:border-primary-500/50 text-sm bg-white/80 backdrop-blur-sm placeholder-gray-500 transition-all duration-300 ease-out hover:border-white/70 focus:shadow-md"
                disabled={isLoading}
              />
              <Button
                onClick={handleSendMessage}
                disabled={!inputMessage.trim() || isLoading}
                size="small"
                className="rounded-full px-4 py-3 bg-gradient-to-r from-primary-400/90 to-primary-500/90 hover:from-primary-500/90 hover:to-primary-600/90 text-white shadow-lg border border-primary-300/20 backdrop-blur-sm hover:scale-105 active:scale-95"
                icon={<Send className="w-4 h-4" />}
              >
                Send
              </Button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage; 