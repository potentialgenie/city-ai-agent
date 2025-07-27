import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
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
  ArrowRight
} from 'lucide-react';
import toast from 'react-hot-toast';

const DashboardPage = () => {
  const { user, userProfile } = useAuth();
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

  // Static daily insights based on user interests
  const getDailyInsights = () => {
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

  // Static alerts
  const alerts = [
    {
      id: 1,
      type: 'traffic',
      icon: <Car className="w-5 h-5" />,
      title: 'Traffic Alert: Main Street',
      description: 'Heavy congestion on Main Street due to road construction. Consider taking Metro Line 2 to avoid 20-minute delays.',
      severity: 'high',
      time: '15 min ago'
    },
    {
      id: 2,
      type: 'weather',
      icon: <Cloud className="w-5 h-5" />,
      title: 'Weather Advisory',
      description: 'Light rain expected between 2-4 PM. Bring an umbrella if you\'re heading to the outdoor tech meetup.',
      severity: 'medium',
      time: '1 hour ago'
    },
    {
      id: 3,
      type: 'schedule',
      icon: <Clock className="w-5 h-5" />,
      title: 'Schedule Optimization',
      description: 'Leave 15 minutes early for your 3 PM meeting. Current traffic patterns suggest delays on your usual route.',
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
      // For now, simulate API call - replace with actual API call later
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      const botResponse = {
        id: Date.now() + 1,
        type: 'bot',
        content: "I understand you're asking about that! Let me check the latest city data and get back to you with personalized insights.",
        timestamp: new Date()
      };

      setMessages(prev => [...prev, botResponse]);
    } catch (error) {
      toast.error('Failed to send message. Please try again.');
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
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-blue-50">
      {/* Left Content - Scrollable */}
      <div className="pr-[35%]">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-heading font-bold text-gray-900">
              Good {new Date().getHours() < 12 ? 'morning' : new Date().getHours() < 17 ? 'afternoon' : 'evening'}, {user?.displayName || user?.email?.split('@')[0] || 'User'}! 👋
            </h1>
            <p className="text-gray-600 mt-2">
              Here's what's happening in your city today
            </p>
          </div>

          {/* Daily Insights Card */}
          <Card className="bg-gradient-to-br from-primary-50 to-secondary-50 border-primary-200 mb-6">
            <Card.Header>
              <Card.Title className="flex items-center space-x-2 text-primary-800">
                <Lightbulb className="w-5 h-5" />
                <span>Your Day at a Glance</span>
              </Card.Title>
            </Card.Header>
            <Card.Content>
              <div className="space-y-4">
                {getDailyInsights().map((insight, index) => (
                  <div key={index} className="flex items-start space-x-3 p-3 bg-white/60 rounded-lg border border-primary-100">
                    <div className="text-primary-600 mt-0.5">
                      {insight.icon}
                    </div>
                    <div className="flex-1">
                      <h4 className="font-medium text-gray-900 text-sm">{insight.title}</h4>
                      <p className="text-gray-600 text-xs mt-1">{insight.description}</p>
                    </div>
                  </div>
                ))}
              </div>
            </Card.Content>
          </Card>

          {/* Smart Alerts Section */}
          <Card>
            <Card.Header>
              <Card.Title className="flex items-center space-x-2">
                <AlertTriangle className="w-5 h-5 text-accent-600" />
                <span>Smart Alerts & Recommendations</span>
              </Card.Title>
              <Card.Description>
                Personalized alerts based on your schedule and city conditions
              </Card.Description>
            </Card.Header>
            <Card.Content>
              <div className="space-y-4">
                {alerts.map((alert) => (
                  <div
                    key={alert.id}
                    className={`border-l-4 pl-4 py-3 rounded-r-lg ${getSeverityColor(alert.severity)}`}
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex items-start space-x-3">
                        <div className="text-gray-600 mt-0.5">
                          {alert.icon}
                        </div>
                        <div className="flex-1">
                          <div className="flex items-center space-x-2">
                            <h4 className="font-medium text-gray-900 text-sm">{alert.title}</h4>
                            <span className="text-xs">{getSeverityIcon(alert.severity)}</span>
                          </div>
                          <p className="text-gray-600 text-xs mt-1">{alert.description}</p>
                          <p className="text-gray-500 text-xs mt-2">{alert.time}</p>
                        </div>
                      </div>
                      <Button variant="ghost" size="small" className="text-gray-400 hover:text-gray-600">
                        <ArrowRight className="w-3 h-3" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            </Card.Content>
          </Card>
        </div>
      </div>

      {/* Right Side - Fixed Chatbot */}
      <div className="fixed right-0 top-16 bottom-0 w-[35%] bg-gradient-to-b from-white/90 via-white/85 to-white/90 backdrop-blur-md border-l border-white/30 shadow-xl">
        <div className="h-full flex flex-col">
          {/* Chatbot Header */}
          <div className="bg-gradient-to-r from-secondary-400/80 via-primary-500/70 to-secondary-400/80 backdrop-blur-md text-white p-4 border-b border-white/10">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-white/10 backdrop-blur-sm rounded-full flex items-center justify-center border border-white/20">
                <MessageSquare className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-semibold text-lg">UrbanPulse AI Assistant</h3>
                <p className="text-white/70 text-sm">Ask me anything about your city</p>
              </div>
            </div>
          </div>
          
          {/* Messages Container */}
          <div className="flex-1 overflow-y-auto p-4 bg-gradient-to-b from-gray-50/80 via-gray-50/60 to-gray-50/80 backdrop-blur-sm space-y-4">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[80%] px-4 py-3 rounded-2xl backdrop-blur-sm ${
                    message.type === 'user'
                      ? 'bg-gradient-to-r from-primary-400/90 to-primary-500/90 text-white shadow-lg border border-primary-300/20'
                      : 'bg-white/80 text-gray-800 border border-white/40 shadow-sm backdrop-blur-sm'
                  }`}
                >
                  <p className="text-sm leading-relaxed">{message.content}</p>
                  <p className="text-xs opacity-70 mt-2 text-right">
                    {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </p>
                </div>
              </div>
            ))}
            {isLoading && (
              <div className="flex justify-start">
                <div className="bg-white/90 text-gray-800 border border-white/50 px-4 py-3 rounded-2xl shadow-sm backdrop-blur-sm">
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
          <div className="p-4 bg-gradient-to-t from-white/95 via-white/90 to-white/95 backdrop-blur-sm border-t border-white/20">
            <div className="flex space-x-3">
              <input
                type="text"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Ask about events, traffic, weather..."
                className="flex-1 px-4 py-3 border border-white/50 rounded-full focus:ring-2 focus:ring-primary-500/50 focus:border-primary-500/50 text-sm bg-white/80 backdrop-blur-sm placeholder-gray-500"
                disabled={isLoading}
              />
              <Button
                onClick={handleSendMessage}
                disabled={!inputMessage.trim() || isLoading}
                size="small"
                className="rounded-full px-4 py-3 bg-gradient-to-r from-primary-400/90 to-primary-500/90 hover:from-primary-500/90 hover:to-primary-600/90 text-white shadow-lg border border-primary-300/20 backdrop-blur-sm"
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