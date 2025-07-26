import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import { 
  User, 
  Mail, 
  MapPin, 
  Bell, 
  Shield, 
  Smartphone,
  Settings,
  Camera,
  Save,
  Edit3
} from 'lucide-react';

const ProfilePage = () => {
  const { user } = useAuth();
  const [isEditing, setIsEditing] = useState(false);
  const [profileData, setProfileData] = useState({
    displayName: user?.displayName || '',
    email: user?.email || '',
    location: 'San Francisco, CA',
    bio: 'Urban explorer passionate about smart city technologies and sustainable living.',
    phone: '+1 (555) 123-4567'
  });

  const [preferences, setPreferences] = useState({
    emailNotifications: true,
    pushNotifications: true,
    locationServices: true,
    dataSharing: false,
    weeklyDigest: true,
    eventAlerts: true,
    trafficUpdates: true,
    weatherAlerts: false
  });

  const handleSave = () => {
    // Here you would typically save to Firebase/backend
    console.log('Saving profile:', profileData);
    setIsEditing(false);
  };

  const handlePreferenceChange = (key) => {
    setPreferences(prev => ({
      ...prev,
      [key]: !prev[key]
    }));
  };

  const stats = [
    { label: 'Days Active', value: '127', icon: <User className="w-5 h-5" /> },
    { label: 'Events Attended', value: '23', icon: <MapPin className="w-5 h-5" /> },
    { label: 'Reports Submitted', value: '8', icon: <Shield className="w-5 h-5" /> },
    { label: 'Insights Shared', value: '45', icon: <Bell className="w-5 h-5" /> }
  ];

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-heading font-bold text-gray-900">Profile Settings</h1>
          <p className="text-gray-600 mt-2">Manage your account and preferences</p>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Profile Card */}
          <div className="lg:col-span-1">
            <Card className="text-center">
              <div className="relative inline-block mb-4">
                <img
                  className="w-24 h-24 rounded-full mx-auto shadow-medium"
                  src={user?.photoURL || `https://ui-avatars.com/api/?name=${encodeURIComponent(user?.displayName || user?.email || 'User')}&background=0ea5e9&color=fff&size=200`}
                  alt="Profile"
                />
                <button className="absolute bottom-0 right-0 w-8 h-8 bg-primary-500 text-white rounded-full flex items-center justify-center shadow-medium hover:bg-primary-600 transition-colors">
                  <Camera className="w-4 h-4" />
                </button>
              </div>
              
              <h2 className="text-xl font-heading font-semibold text-gray-900">
                {user?.displayName || 'User'}
              </h2>
              <p className="text-gray-600 text-sm mb-4">{user?.email}</p>
              
              <div className="text-center mb-4">
                <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                  <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
                  Active
                </span>
              </div>

              {/* Stats */}
              <div className="grid grid-cols-2 gap-4 mt-6">
                {stats.map((stat, index) => (
                  <div key={index} className="text-center">
                    <div className="w-10 h-10 bg-primary-50 text-primary-600 rounded-lg flex items-center justify-center mx-auto mb-2">
                      {stat.icon}
                    </div>
                    <div className="text-lg font-bold text-gray-900">{stat.value}</div>
                    <div className="text-xs text-gray-600">{stat.label}</div>
                  </div>
                ))}
              </div>
            </Card>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Personal Information */}
            <Card>
              <Card.Header>
                <div className="flex items-center justify-between">
                  <Card.Title className="flex items-center space-x-2">
                    <User className="w-5 h-5 text-primary-600" />
                    <span>Personal Information</span>
                  </Card.Title>
                  <Button
                    variant="outline"
                    size="small"
                    onClick={() => setIsEditing(!isEditing)}
                    icon={<Edit3 className="w-4 h-4" />}
                  >
                    {isEditing ? 'Cancel' : 'Edit'}
                  </Button>
                </div>
              </Card.Header>
              <Card.Content>
                <div className="space-y-4">
                  <Input
                    label="Full Name"
                    value={profileData.displayName}
                    onChange={(e) => setProfileData(prev => ({ ...prev, displayName: e.target.value }))}
                    disabled={!isEditing}
                    icon={<User className="w-4 h-4" />}
                  />
                  
                  <Input
                    label="Email Address"
                    value={profileData.email}
                    disabled={true}
                    icon={<Mail className="w-4 h-4" />}
                    helper="Email cannot be changed"
                  />
                  
                  <Input
                    label="Location"
                    value={profileData.location}
                    onChange={(e) => setProfileData(prev => ({ ...prev, location: e.target.value }))}
                    disabled={!isEditing}
                    icon={<MapPin className="w-4 h-4" />}
                  />
                  
                  <Input
                    label="Phone Number"
                    value={profileData.phone}
                    onChange={(e) => setProfileData(prev => ({ ...prev, phone: e.target.value }))}
                    disabled={!isEditing}
                    icon={<Smartphone className="w-4 h-4" />}
                  />

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Bio</label>
                    <textarea
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-50 disabled:text-gray-500"
                      rows={3}
                      value={profileData.bio}
                      onChange={(e) => setProfileData(prev => ({ ...prev, bio: e.target.value }))}
                      disabled={!isEditing}
                      placeholder="Tell us about yourself..."
                    />
                  </div>

                  {isEditing && (
                    <div className="flex space-x-3 pt-4">
                      <Button onClick={handleSave} icon={<Save className="w-4 h-4" />}>
                        Save Changes
                      </Button>
                      <Button variant="outline" onClick={() => setIsEditing(false)}>
                        Cancel
                      </Button>
                    </div>
                  )}
                </div>
              </Card.Content>
            </Card>

            {/* Notification Preferences */}
            <Card>
              <Card.Header>
                <Card.Title className="flex items-center space-x-2">
                  <Bell className="w-5 h-5 text-secondary-600" />
                  <span>Notification Preferences</span>
                </Card.Title>
              </Card.Header>
              <Card.Content>
                <div className="space-y-4">
                  {Object.entries({
                    emailNotifications: 'Email Notifications',
                    pushNotifications: 'Push Notifications',
                    weeklyDigest: 'Weekly Digest',
                    eventAlerts: 'Event Alerts',
                    trafficUpdates: 'Traffic Updates',
                    weatherAlerts: 'Weather Alerts'
                  }).map(([key, label]) => (
                    <div key={key} className="flex items-center justify-between py-2">
                      <div>
                        <h4 className="text-sm font-medium text-gray-900">{label}</h4>
                        <p className="text-xs text-gray-600">
                          {key === 'emailNotifications' && 'Receive updates via email'}
                          {key === 'pushNotifications' && 'Get push notifications on your device'}
                          {key === 'weeklyDigest' && 'Weekly summary of city insights'}
                          {key === 'eventAlerts' && 'Notifications about local events'}
                          {key === 'trafficUpdates' && 'Real-time traffic information'}
                          {key === 'weatherAlerts' && 'Weather warnings and updates'}
                        </p>
                      </div>
                      <button
                        onClick={() => handlePreferenceChange(key)}
                        className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 ${
                          preferences[key] ? 'bg-primary-600' : 'bg-gray-200'
                        }`}
                      >
                        <span
                          className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                            preferences[key] ? 'translate-x-6' : 'translate-x-1'
                          }`}
                        />
                      </button>
                    </div>
                  ))}
                </div>
              </Card.Content>
            </Card>

            {/* Privacy & Security */}
            <Card>
              <Card.Header>
                <Card.Title className="flex items-center space-x-2">
                  <Shield className="w-5 h-5 text-accent-600" />
                  <span>Privacy & Security</span>
                </Card.Title>
              </Card.Header>
              <Card.Content>
                <div className="space-y-4">
                  <div className="flex items-center justify-between py-2">
                    <div>
                      <h4 className="text-sm font-medium text-gray-900">Location Services</h4>
                      <p className="text-xs text-gray-600">Allow app to access your location for personalized insights</p>
                    </div>
                    <button
                      onClick={() => handlePreferenceChange('locationServices')}
                      className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 ${
                        preferences.locationServices ? 'bg-primary-600' : 'bg-gray-200'
                      }`}
                    >
                      <span
                        className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                          preferences.locationServices ? 'translate-x-6' : 'translate-x-1'
                        }`}
                      />
                    </button>
                  </div>

                  <div className="flex items-center justify-between py-2">
                    <div>
                      <h4 className="text-sm font-medium text-gray-900">Data Sharing</h4>
                      <p className="text-xs text-gray-600">Share anonymized data to improve city services</p>
                    </div>
                    <button
                      onClick={() => handlePreferenceChange('dataSharing')}
                      className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 ${
                        preferences.dataSharing ? 'bg-primary-600' : 'bg-gray-200'
                      }`}
                    >
                      <span
                        className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                          preferences.dataSharing ? 'translate-x-6' : 'translate-x-1'
                        }`}
                      />
                    </button>
                  </div>

                  <div className="pt-4">
                    <Button variant="outline" size="small">
                      Change Password
                    </Button>
                  </div>
                </div>
              </Card.Content>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProfilePage; 