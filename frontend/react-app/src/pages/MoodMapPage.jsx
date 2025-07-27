import React, { useEffect, useRef, useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import { 
  MapPin, 
  RefreshCw, 
  Info,
  TrendingUp,
  Heart,
  Coffee,
  Music,
  Camera,
  Utensils,
  Car,
  Home,
  Building,
  TreePine,
  ShoppingBag,
  Users,
  Zap
} from 'lucide-react';
import toast from 'react-hot-toast';

const MoodMapPage = () => {
  const { user } = useAuth();
  const mapRef = useRef(null);
  const [map, setMap] = useState(null);
  const [markers, setMarkers] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  // Sample data for mood map
  const sampleMoodData = [
    { lat: 12.9716, lng: 77.5946, emoji: '😊', mood: 'Happy', location: 'MG Road', timestamp: '2024-01-15T10:30:00Z' },
    { lat: 12.9789, lng: 77.5917, emoji: '☕', mood: 'Relaxed', location: 'Cafe Coffee Day', timestamp: '2024-01-15T11:15:00Z' },
    { lat: 12.9758, lng: 77.5995, emoji: '🎵', mood: 'Energetic', location: 'Forum Mall', timestamp: '2024-01-15T12:00:00Z' },
    { lat: 12.9730, lng: 77.6097, emoji: '📸', mood: 'Excited', location: 'Lalbagh Garden', timestamp: '2024-01-15T13:30:00Z' },
    { lat: 12.9850, lng: 77.6068, emoji: '🍕', mood: 'Satisfied', location: 'Pizza Hut', timestamp: '2024-01-15T14:15:00Z' },
    { lat: 12.9699, lng: 77.5979, emoji: '🚗', mood: 'Frustrated', location: 'Traffic Signal', timestamp: '2024-01-15T15:00:00Z' },
    { lat: 12.9819, lng: 77.5946, emoji: '🏠', mood: 'Comfortable', location: 'Residential Area', timestamp: '2024-01-15T16:30:00Z' },
    { lat: 12.9768, lng: 77.6037, emoji: '🏢', mood: 'Focused', location: 'Office District', timestamp: '2024-01-15T17:15:00Z' },
    { lat: 12.9720, lng: 77.6088, emoji: '🌳', mood: 'Peaceful', location: 'Cubbon Park', timestamp: '2024-01-15T18:00:00Z' },
    { lat: 12.9799, lng: 77.5967, emoji: '🛍️', mood: 'Excited', location: 'Commercial Street', timestamp: '2024-01-15T19:30:00Z' },
    { lat: 12.9748, lng: 77.6028, emoji: '👥', mood: 'Social', location: 'Community Center', timestamp: '2024-01-15T20:15:00Z' },
    { lat: 12.9777, lng: 77.6059, emoji: '⚡', mood: 'Energetic', location: 'Tech Hub', timestamp: '2024-01-15T21:00:00Z' }
  ];

  // Initialize Google Maps
  useEffect(() => {
    const initMap = () => {
      if (!window.google) {
        console.error('Google Maps not loaded');
        toast.error('Failed to load Google Maps');
        setIsLoading(false);
        return;
      }

      // Bangalore coordinates
      const bangalore = { lat: 12.9716, lng: 77.5946 };
      
      const mapInstance = new window.google.maps.Map(mapRef.current, {
        center: bangalore,
        zoom: 13,
        mapTypeId: window.google.maps.MapTypeId.ROADMAP,
        styles: [
          {
            featureType: 'poi',
            elementType: 'labels',
            stylers: [{ visibility: 'off' }]
          }
        ]
      });

      setMap(mapInstance);
      setIsLoading(false);
    };

    // Load Google Maps script
    const loadGoogleMaps = () => {
      const script = document.createElement('script');
      script.src = `https://maps.googleapis.com/maps/api/js?key=${import.meta.env.VITE_APP_GOOGLE_MAPS_API_KEY}&libraries=places`;
      script.async = true;
      script.defer = true;
      script.onload = initMap;
      script.onerror = () => {
        console.error('Failed to load Google Maps');
        toast.error('Failed to load Google Maps');
        setIsLoading(false);
      };
      document.head.appendChild(script);
    };

    if (!window.google) {
      loadGoogleMaps();
    } else {
      initMap();
    }
  }, []);

  // Add markers when map is ready
  useEffect(() => {
    if (!map) return;

    const newMarkers = sampleMoodData.map((data, index) => {
      const marker = new window.google.maps.Marker({
        position: { lat: data.lat, lng: data.lng },
        map: map,
        title: `${data.mood} at ${data.location}`,
        icon: {
          url: `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(`
            <svg width="40" height="40" xmlns="http://www.w3.org/2000/svg">
              <circle cx="20" cy="20" r="18" fill="white" stroke="#3B82F6" stroke-width="2"/>
              <text x="20" y="25" font-family="Arial" font-size="16" text-anchor="middle" fill="#3B82F6">${data.emoji}</text>
            </svg>
          `)}`,
          scaledSize: new window.google.maps.Size(40, 40),
          anchor: new window.google.maps.Point(20, 20)
        }
      });

      // Add info window
      const infoWindow = new window.google.maps.InfoWindow({
        content: `
          <div style="padding: 10px; max-width: 200px;">
            <div style="font-size: 24px; text-align: center; margin-bottom: 8px;">${data.emoji}</div>
            <div style="font-weight: bold; color: #1F2937; margin-bottom: 4px;">${data.mood}</div>
            <div style="color: #6B7280; font-size: 12px; margin-bottom: 4px;">${data.location}</div>
            <div style="color: #9CA3AF; font-size: 11px;">${new Date(data.timestamp).toLocaleString()}</div>
          </div>
        `
      });

      marker.addListener('click', () => {
        infoWindow.open(map, marker);
      });

      return { marker, infoWindow, data };
    });

    setMarkers(newMarkers);

    // Cleanup markers on unmount
    return () => {
      newMarkers.forEach(({ marker, infoWindow }) => {
        window.google.maps.event.clearInstanceListeners(marker);
        marker.setMap(null);
        infoWindow.close();
      });
    };
  }, [map]);

  const handleRefresh = () => {
    setIsLoading(true);
    // Simulate API call
    setTimeout(() => {
      setIsLoading(false);
      toast.success('Mood map refreshed!');
    }, 1000);
  };

  const getMoodStats = () => {
    const moodCounts = sampleMoodData.reduce((acc, data) => {
      acc[data.mood] = (acc[data.mood] || 0) + 1;
      return acc;
    }, {});

    return Object.entries(moodCounts).map(([mood, count]) => ({
      mood,
      count,
      emoji: sampleMoodData.find(d => d.mood === mood)?.emoji || '😊'
    }));
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-blue-50 animate-fade-in">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8 animate-slide-in">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-heading font-bold text-gray-900 transition-all duration-300 ease-out">
                City Mood Map
              </h1>
              <p className="text-gray-600 mt-2 transition-all duration-300 ease-out">
                Explore the emotional pulse of Bangalore through real-time mood indicators
              </p>
            </div>
            <Button
              onClick={handleRefresh}
              loading={isLoading}
              icon={<RefreshCw className="w-4 h-4" />}
              className="bg-gradient-to-r from-primary-500 to-primary-600 hover:from-primary-600 hover:to-primary-700 text-white shadow-lg hover:scale-105 active:scale-95"
            >
              Refresh Map
            </Button>
          </div>
        </div>

        <div className="grid lg:grid-cols-3 gap-6">
          {/* Map Container */}
          <div className="lg:col-span-2">
            <Card className="p-0 overflow-hidden animate-fade-in stagger-1" hover>
              <div className="relative">
                {isLoading && (
                  <div className="absolute inset-0 bg-white/80 backdrop-blur-sm flex items-center justify-center z-10">
                    <div className="text-center">
                      <div className="w-8 h-8 animate-spin rounded-full border-2 border-primary-500 border-t-transparent mx-auto mb-2"></div>
                      <p className="text-sm text-gray-600">Loading mood map...</p>
                    </div>
                  </div>
                )}
                <div 
                  ref={mapRef} 
                  className="w-full h-[600px] rounded-lg"
                  style={{ minHeight: '600px' }}
                ></div>
              </div>
            </Card>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Mood Statistics */}
            <Card hover animate className="animate-fade-in stagger-2">
              <Card.Header>
                <Card.Title className="flex items-center space-x-2">
                  <TrendingUp className="w-5 h-5 text-primary-600" />
                  <span>Mood Statistics</span>
                </Card.Title>
              </Card.Header>
              <Card.Content>
                <div className="space-y-3">
                  {getMoodStats().map((stat, index) => (
                    <div 
                      key={stat.mood}
                      className="flex items-center justify-between p-3 bg-gray-50 rounded-lg transition-all duration-300 ease-out hover:shadow-soft hover:scale-[1.02]"
                      style={{ animationDelay: `${index * 0.1}s` }}
                    >
                      <div className="flex items-center space-x-3">
                        <span className="text-2xl">{stat.emoji}</span>
                        <span className="font-medium text-gray-900">{stat.mood}</span>
                      </div>
                      <span className="text-sm font-semibold text-primary-600 bg-primary-100 px-2 py-1 rounded-full">
                        {stat.count}
                      </span>
                    </div>
                  ))}
                </div>
              </Card.Content>
            </Card>

            {/* Legend */}
            <Card hover animate className="animate-fade-in stagger-3">
              <Card.Header>
                <Card.Title className="flex items-center space-x-2">
                  <Info className="w-5 h-5 text-secondary-600" />
                  <span>Mood Legend</span>
                </Card.Title>
              </Card.Header>
              <Card.Content>
                <div className="space-y-3">
                  <div className="flex items-center space-x-3 p-2 bg-green-50 rounded-lg">
                    <span className="text-lg">😊</span>
                    <span className="text-sm text-gray-700">Happy & Positive</span>
                  </div>
                  <div className="flex items-center space-x-3 p-2 bg-blue-50 rounded-lg">
                    <span className="text-lg">☕</span>
                    <span className="text-sm text-gray-700">Relaxed & Calm</span>
                  </div>
                  <div className="flex items-center space-x-3 p-2 bg-yellow-50 rounded-lg">
                    <span className="text-lg">🎵</span>
                    <span className="text-sm text-gray-700">Energetic & Excited</span>
                  </div>
                  <div className="flex items-center space-x-3 p-2 bg-red-50 rounded-lg">
                    <span className="text-lg">🚗</span>
                    <span className="text-sm text-gray-700">Frustrated & Stressed</span>
                  </div>
                  <div className="flex items-center space-x-3 p-2 bg-purple-50 rounded-lg">
                    <span className="text-lg">🏠</span>
                    <span className="text-sm text-gray-700">Comfortable & Safe</span>
                  </div>
                </div>
              </Card.Content>
            </Card>

            {/* Quick Actions */}
            <Card hover animate className="animate-fade-in stagger-4">
              <Card.Header>
                <Card.Title className="flex items-center space-x-2">
                  <MapPin className="w-5 h-5 text-accent-600" />
                  <span>Quick Actions</span>
                </Card.Title>
              </Card.Header>
              <Card.Content>
                <div className="space-y-2">
                  <Button 
                    variant="outline" 
                    size="small" 
                    className="w-full justify-start"
                    onClick={() => map?.setZoom(15)}
                  >
                    <MapPin className="w-4 h-4 mr-2" />
                    Zoom In
                  </Button>
                  <Button 
                    variant="outline" 
                    size="small" 
                    className="w-full justify-start"
                    onClick={() => map?.setZoom(10)}
                  >
                    <MapPin className="w-4 h-4 mr-2" />
                    Zoom Out
                  </Button>
                  <Button 
                    variant="outline" 
                    size="small" 
                    className="w-full justify-start"
                    onClick={() => map?.panTo({ lat: 12.9716, lng: 77.5946 })}
                  >
                    <Home className="w-4 h-4 mr-2" />
                    Center Map
                  </Button>
                </div>
              </Card.Content>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MoodMapPage; 