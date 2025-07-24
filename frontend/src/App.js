import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { Send, Bot, User, Loader, MapPin, Cloud, Car, AlertCircle } from 'lucide-react';
import './App.css';

// API base URL - Try demo mode first (port 8001), fallback to full mode (port 8000)
const API_BASE_URL = process.env.REACT_APP_DEMO_MODE === 'true'
  ? 'http://localhost:8001/api/v1'
  : process.env.NODE_ENV === 'production' 
    ? '/api/v1' 
    : 'http://localhost:8000/api/v1';

function App() {
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      type: 'bot',
      content: "🏙️ Welcome to Bangalore City AI Agent! I can help you with weather, traffic, places, events, and more about Bangalore. What would you like to know?",
      timestamp: new Date().toLocaleTimeString()
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [serviceStatus, setServiceStatus] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Fetch service status on component mount
    fetchServiceStatus();
  }, []);

  const fetchServiceStatus = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/service/status`);
      setServiceStatus(response.data);
    } catch (error) {
      console.error('Error fetching service status:', error);
    }
  };

  const sendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: inputValue,
      timestamp: new Date().toLocaleTimeString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}/query`, {
        question: inputValue
      });

      const botMessage = {
        id: Date.now() + 1,
        type: 'bot',
        content: response.data.response,
        timestamp: new Date().toLocaleTimeString(),
        agent: response.data.agent,
        tools_used: response.data.tools_used
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      const errorMessage = {
        id: Date.now() + 1,
        type: 'bot',
        content: `❌ Sorry, I encountered an error: ${error.response?.data?.detail || error.message}`,
        timestamp: new Date().toLocaleTimeString(),
        isError: true
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const quickQuestions = [
    { icon: <Cloud size={16} />, text: "What's the weather in Koramangala?", category: "weather" },
    { icon: <Car size={16} />, text: "How is traffic in Whitefield?", category: "traffic" },
    { icon: <MapPin size={16} />, text: "Find hospitals near Electronic City", category: "places" },
    { icon: <Bot size={16} />, text: "What's trending in Bangalore today?", category: "social" }
  ];

  const handleQuickQuestion = (question) => {
    setInputValue(question);
  };

  return (
    <div className="app">
      <div className="container">
        {/* Header */}
        <div className="header">
          <div className="header-content">
            <h1>🏙️ Bangalore City AI Agent</h1>
            <p>Your intelligent assistant for Bangalore city information</p>
            {serviceStatus && (
              <div className="service-status">
                <span className={`status-indicator ${serviceStatus.service_status}`}>
                  ●
                </span>
                Service: {serviceStatus.service_status} | 
                Records: {serviceStatus.vector_store_stats.total_records}
              </div>
            )}
          </div>
        </div>

        {/* Messages Container */}
        <div className="messages-container">
          {messages.map((message) => (
            <div key={message.id} className={`message ${message.type}`}>
              <div className="message-icon">
                {message.type === 'user' ? <User size={20} /> : <Bot size={20} />}
              </div>
              <div className="message-content">
                <div className="message-text">
                  {message.content}
                </div>
                <div className="message-meta">
                  {message.timestamp}
                  {message.agent && (
                    <span className="agent-info"> • {message.agent}</span>
                  )}
                  {message.tools_used && message.tools_used.length > 0 && (
                    <span className="tools-info"> • Tools: {message.tools_used.join(', ')}</span>
                  )}
                </div>
              </div>
            </div>
          ))}
          
          {isLoading && (
            <div className="message bot">
              <div className="message-icon">
                <Loader size={20} className="spinning" />
              </div>
              <div className="message-content">
                <div className="message-text">
                  Thinking...
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Quick Questions */}
        <div className="quick-questions">
          <div className="quick-questions-title">Quick Questions:</div>
          <div className="quick-questions-grid">
            {quickQuestions.map((question, index) => (
              <button
                key={index}
                className="quick-question-btn"
                onClick={() => handleQuickQuestion(question.text)}
                disabled={isLoading}
              >
                {question.icon}
                <span>{question.text}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Input Area */}
        <div className="input-area">
          <div className="input-container">
            <textarea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask me anything about Bangalore..."
              disabled={isLoading}
              rows="1"
            />
            <button
              onClick={sendMessage}
              disabled={!inputValue.trim() || isLoading}
              className="send-button"
            >
              <Send size={20} />
            </button>
          </div>
          <div className="input-help">
            Press Enter to send • Try asking about weather, traffic, places, or events
          </div>
        </div>
      </div>
    </div>
  );
}

export default App; 