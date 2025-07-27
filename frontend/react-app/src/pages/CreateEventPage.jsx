import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { apiService } from '../lib/api';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import { 
  Calendar, 
  Clock, 
  MapPin, 
  FileText, 
  Repeat, 
  Plus,
  ArrowLeft,
  Save,
  X
} from 'lucide-react';
import toast from 'react-hot-toast';

const CreateEventPage = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);
  const [showLocationFields, setShowLocationFields] = useState(false);
  const [showRecurrenceFields, setShowRecurrenceFields] = useState(false);

  const [formData, setFormData] = useState({
    title: '',
    description: '',
    event_type: 'personal',
    start_time: '',
    end_time: '',
    is_recurring: false,
    recurrence_pattern: '',
    source_location: {
      name: '',
      address: ''
    },
    destination_location: {
      name: '',
      address: ''
    }
  });

  const eventTypes = [
    { value: 'work', label: 'Work', icon: '💼' },
    { value: 'personal', label: 'Personal', icon: '👤' },
    { value: 'meeting', label: 'Meeting', icon: '🤝' },
    { value: 'travel', label: 'Travel', icon: '✈️' },
    { value: 'leisure', label: 'Leisure', icon: '🎉' },
    { value: 'other', label: 'Other', icon: '📝' }
  ];

  const recurrencePatterns = [
    { value: 'daily', label: 'Daily' },
    { value: 'weekly', label: 'Weekly' },
    { value: 'monthly', label: 'Monthly' },
    { value: 'yearly', label: 'Yearly' }
  ];

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleLocationChange = (locationType, field, value) => {
    setFormData(prev => ({
      ...prev,
      [locationType]: {
        ...prev[locationType],
        [field]: value
      }
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.title.trim()) {
      toast.error('Please enter an event title');
      return;
    }

    if (!formData.description.trim()) {
      toast.error('Please enter an event description');
      return;
    }

    setIsLoading(true);
    try {
      // Prepare the event data
      const eventData = {
        title: formData.title,
        description: formData.description,
        event_type: formData.event_type,
        start_time: formData.start_time ? new Date(formData.start_time).toISOString() : null,
        end_time: formData.end_time ? new Date(formData.end_time).toISOString() : null,
        is_recurring: formData.is_recurring,
        recurrence_pattern: formData.is_recurring ? formData.recurrence_pattern : null,
        source_location: formData.source_location.name || formData.source_location.address ? formData.source_location : null,
        destination_location: formData.destination_location.name || formData.destination_location.address ? formData.destination_location : null
      };

      // Create the event
      const createdEvent = await apiService.createUserEvent(user.uid, eventData);
      
      toast.success('Event created successfully!');
      navigate('/dashboard');
    } catch (error) {
      console.error('Error creating event:', error);
      toast.error('Failed to create event. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const getEventTypeIcon = (type) => {
    const eventType = eventTypes.find(et => et.value === type);
    return eventType ? eventType.icon : '📝';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-blue-50 py-4 animate-fade-in">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-6 animate-slide-in">
          <div className="flex items-center space-x-4 mb-3">
            <Button
              variant="outline"
              size="small"
              onClick={() => navigate('/dashboard')}
              icon={<ArrowLeft className="w-4 h-4" />}
              className="hover:scale-105 active:scale-95"
            >
              Back to Dashboard
            </Button>
          </div>
          <h1 className="text-2xl font-heading font-bold text-gray-900 transition-all duration-300 ease-out">
            Create New Event
          </h1>
          <p className="text-gray-600 mt-1 text-sm transition-all duration-300 ease-out">
            Add a new event to your schedule and get personalized insights
          </p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="flex gap-6">
            {/* Left Column - All Form Inputs */}
            <div className="flex-1 space-y-4">
              {/* Basic Event Details */}
              <Card hover animate className="animate-fade-in stagger-1">
                <Card.Header>
                  <Card.Title className="flex items-center space-x-2 text-sm">
                    <FileText className="w-4 h-4 text-primary-600 transition-transform duration-300 ease-out group-hover:scale-110" />
                    <span>Event Details</span>
                  </Card.Title>
                </Card.Header>
                <Card.Content className="space-y-3">
                  <Input
                    label="Event Title *"
                    value={formData.title}
                    onChange={(e) => handleInputChange('title', e.target.value)}
                    placeholder="Enter event title"
                    required
                  />
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1 transition-colors duration-300 ease-out">
                      Event Description *
                    </label>
                    <textarea
                      value={formData.description}
                      onChange={(e) => handleInputChange('description', e.target.value)}
                      placeholder="Describe your event..."
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-all duration-300 ease-out hover:border-gray-400 hover:shadow-sm focus:shadow-md"
                      rows={3}
                      required
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2 transition-colors duration-300 ease-out">
                      Event Type *
                    </label>
                    <div className="grid grid-cols-2 gap-2">
                      {eventTypes.map((type, index) => (
                        <button
                          key={type.value}
                          type="button"
                          onClick={() => handleInputChange('event_type', type.value)}
                          className={`p-2 rounded-lg border-2 text-left transition-all duration-300 ease-out hover:scale-105 active:scale-95 ${
                            formData.event_type === type.value
                              ? 'border-primary-500 bg-primary-50 text-primary-700 shadow-medium'
                              : 'border-gray-200 hover:border-gray-300 hover:shadow-soft'
                          }`}
                          style={{ animationDelay: `${index * 0.1}s` }}
                        >
                          <div className="flex items-center space-x-2">
                            <span className="text-base transition-transform duration-300 ease-out group-hover:scale-110">{type.icon}</span>
                            <span className="font-medium text-sm">{type.label}</span>
                          </div>
                        </button>
                      ))}
                    </div>
                    {formData.event_type && (
                      <div className="mt-2 p-2 bg-gray-50 rounded-lg animate-scale-in">
                        <div className="flex items-center space-x-2">
                          <span className="text-base transition-transform duration-300 ease-out group-hover:scale-110">{getEventTypeIcon(formData.event_type)}</span>
                          <span className="text-xs text-gray-600">
                            Selected: {eventTypes.find(t => t.value === formData.event_type)?.label}
                          </span>
                        </div>
                      </div>
                    )}
                  </div>
                </Card.Content>
              </Card>

              {/* Date & Time */}
              <Card hover animate className="animate-fade-in stagger-2">
                <Card.Header>
                  <Card.Title className="flex items-center space-x-2 text-sm">
                    <Clock className="w-4 h-4 text-secondary-600 transition-transform duration-300 ease-out group-hover:scale-110" />
                    <span>Date & Time</span>
                  </Card.Title>
                </Card.Header>
                <Card.Content className="space-y-3">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    <Input
                      label="Start Date & Time"
                      type="datetime-local"
                      value={formData.start_time}
                      onChange={(e) => handleInputChange('start_time', e.target.value)}
                    />
                    
                    <Input
                      label="End Date & Time"
                      type="datetime-local"
                      value={formData.end_time}
                      onChange={(e) => handleInputChange('end_time', e.target.value)}
                    />
                  </div>
                </Card.Content>
              </Card>

              {/* Recurrence */}
              <Card hover animate className="animate-fade-in stagger-3">
                <Card.Header>
                  <Card.Title className="flex items-center space-x-2 text-sm">
                    <Repeat className="w-4 h-4 text-accent-600 transition-transform duration-300 ease-out group-hover:scale-110" />
                    <span>Recurrence</span>
                  </Card.Title>
                </Card.Header>
                <Card.Content className="space-y-3">
                  <div className="flex items-center space-x-3">
                    <input
                      type="checkbox"
                      id="is_recurring"
                      checked={formData.is_recurring}
                      onChange={(e) => {
                        handleInputChange('is_recurring', e.target.checked);
                        if (!e.target.checked) {
                          handleInputChange('recurrence_pattern', '');
                        }
                      }}
                      className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500 transition-all duration-300 ease-out hover:scale-110"
                    />
                    <label htmlFor="is_recurring" className="text-sm font-medium text-gray-700 transition-colors duration-300 ease-out">
                      This is a recurring event
                    </label>
                  </div>

                  {formData.is_recurring && (
                    <div className="animate-scale-in">
                      <label className="block text-sm font-medium text-gray-700 mb-1 transition-colors duration-300 ease-out">
                        Recurrence Pattern
                      </label>
                      <select
                        value={formData.recurrence_pattern}
                        onChange={(e) => handleInputChange('recurrence_pattern', e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-all duration-300 ease-out hover:border-gray-400 hover:shadow-sm focus:shadow-md"
                      >
                        <option value="">Select pattern</option>
                        {recurrencePatterns.map((pattern) => (
                          <option key={pattern.value} value={pattern.value}>
                            {pattern.label}
                          </option>
                        ))}
                      </select>
                    </div>
                  )}
                </Card.Content>
              </Card>

              {/* Locations */}
              <Card hover animate className="animate-fade-in stagger-4">
                <Card.Header>
                  <Card.Title className="flex items-center space-x-2 text-sm">
                    <MapPin className="w-4 h-4 text-accent-600 transition-transform duration-300 ease-out group-hover:scale-110" />
                    <span>Locations</span>
                  </Card.Title>
                </Card.Header>
                <Card.Content className="space-y-3">
                  <div className="flex items-center space-x-3 mb-3">
                    <input
                      type="checkbox"
                      id="show_locations"
                      checked={showLocationFields}
                      onChange={(e) => setShowLocationFields(e.target.checked)}
                      className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500 transition-all duration-300 ease-out hover:scale-110"
                    />
                    <label htmlFor="show_locations" className="text-sm font-medium text-gray-700 transition-colors duration-300 ease-out">
                      Add location details
                    </label>
                  </div>

                  {showLocationFields && (
                    <div className="space-y-3 animate-scale-in">
                      {/* Source Location */}
                      <div className="border border-gray-200 rounded-lg p-3 transition-all duration-300 ease-out hover:shadow-soft">
                        <h4 className="font-medium text-gray-900 mb-2 text-sm transition-colors duration-300 ease-out">Starting Location</h4>
                        <div className="space-y-2">
                          <Input
                            label="Location Name"
                            value={formData.source_location.name}
                            onChange={(e) => handleLocationChange('source_location', 'name', e.target.value)}
                            placeholder="e.g., Home, Office"
                          />
                          <Input
                            label="Address"
                            value={formData.source_location.address}
                            onChange={(e) => handleLocationChange('source_location', 'address', e.target.value)}
                            placeholder="Enter full address"
                          />
                        </div>
                      </div>

                      {/* Destination Location */}
                      <div className="border border-gray-200 rounded-lg p-3 transition-all duration-300 ease-out hover:shadow-soft">
                        <h4 className="font-medium text-gray-900 mb-2 text-sm transition-colors duration-300 ease-out">Destination</h4>
                        <div className="space-y-2">
                          <Input
                            label="Location Name"
                            value={formData.destination_location.name}
                            onChange={(e) => handleLocationChange('destination_location', 'name', e.target.value)}
                            placeholder="e.g., Meeting Room, Restaurant"
                          />
                          <Input
                            label="Address"
                            value={formData.destination_location.address}
                            onChange={(e) => handleLocationChange('destination_location', 'address', e.target.value)}
                            placeholder="Enter full address"
                          />
                        </div>
                      </div>
                    </div>
                  )}
                </Card.Content>
              </Card>

              {/* Action Buttons */}
              <div className="flex justify-end space-x-4 pt-4 animate-fade-in stagger-5">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => navigate('/dashboard')}
                  disabled={isLoading}
                  className="hover:scale-105 active:scale-95"
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  loading={isLoading}
                  icon={<Save className="w-4 h-4" />}
                  className="hover:scale-105 active:scale-95"
                >
                  Create Event
                </Button>
              </div>
            </div>

            {/* Right Column - Fixed Event Preview */}
            <div className="w-80 flex-shrink-0">
              <div className="sticky top-20">
                <Card hover animate className="animate-fade-in stagger-2">
                  <Card.Header>
                    <Card.Title className="flex items-center space-x-2 text-sm">
                      <Calendar className="w-4 h-4 text-primary-600 transition-transform duration-300 ease-out group-hover:scale-110" />
                      <span>Event Preview</span>
                    </Card.Title>
                  </Card.Header>
                  <Card.Content>
                    <div className="space-y-4">
                      {/* Event Card Preview */}
                      <div className="bg-gradient-to-br from-primary-50 to-secondary-50 rounded-lg p-4 border border-primary-200 transition-all duration-300 ease-out hover:shadow-medium hover:scale-[1.02]">
                        <div className="flex items-center space-x-3 mb-3">
                          <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center transition-all duration-300 ease-out hover:scale-110">
                            <span className="text-lg transition-transform duration-300 ease-out group-hover:scale-110">{getEventTypeIcon(formData.event_type)}</span>
                          </div>
                          <div className="flex-1 min-w-0">
                            <h3 className="font-semibold text-gray-900 text-sm transition-colors duration-300 ease-out">
                              {formData.title || 'Event Title'}
                            </h3>
                            <p className="text-xs text-gray-600 transition-colors duration-300 ease-out">
                              {eventTypes.find(t => t.value === formData.event_type)?.label || 'Event Type'}
                            </p>
                          </div>
                        </div>
                        
                        <p className="text-xs text-gray-700 mb-3 leading-relaxed transition-colors duration-300 ease-out">
                          {formData.description || 'Event description will appear here as you type...'}
                        </p>

                        {/* Event Details */}
                        <div className="space-y-2">
                          {formData.start_time && (
                            <div className="flex items-center space-x-2 text-xs text-gray-600 animate-scale-in">
                              <Clock className="w-3 h-3 transition-transform duration-300 ease-out group-hover:scale-110" />
                              <span>
                                {new Date(formData.start_time).toLocaleDateString()} at{' '}
                                {new Date(formData.start_time).toLocaleTimeString([], { 
                                  hour: '2-digit', 
                                  minute: '2-digit' 
                                })}
                              </span>
                            </div>
                          )}
                          
                          {formData.end_time && (
                            <div className="flex items-center space-x-2 text-xs text-gray-600 animate-scale-in">
                              <Clock className="w-3 h-3 transition-transform duration-300 ease-out group-hover:scale-110" />
                              <span>
                                Ends: {new Date(formData.end_time).toLocaleTimeString([], { 
                                  hour: '2-digit', 
                                  minute: '2-digit' 
                                })}
                              </span>
                            </div>
                          )}

                          {formData.is_recurring && formData.recurrence_pattern && (
                            <div className="flex items-center space-x-2 text-xs text-gray-600 animate-scale-in">
                              <Repeat className="w-3 h-3 transition-transform duration-300 ease-out group-hover:scale-110" />
                              <span>Repeats {formData.recurrence_pattern}</span>
                            </div>
                          )}

                          {showLocationFields && (formData.source_location.name || formData.source_location.address) && (
                            <div className="flex items-center space-x-2 text-xs text-gray-600 animate-scale-in">
                              <MapPin className="w-3 h-3 transition-transform duration-300 ease-out group-hover:scale-110" />
                              <span>
                                From: {formData.source_location.name || formData.source_location.address}
                              </span>
                            </div>
                          )}

                          {showLocationFields && (formData.destination_location.name || formData.destination_location.address) && (
                            <div className="flex items-center space-x-2 text-xs text-gray-600 animate-scale-in">
                              <MapPin className="w-3 h-3 transition-transform duration-300 ease-out group-hover:scale-110" />
                              <span>
                                To: {formData.destination_location.name || formData.destination_location.address}
                              </span>
                            </div>
                          )}
                        </div>
                      </div>

                      {/* Form Progress */}
                      <div className="space-y-2 animate-fade-in">
                        <h4 className="text-xs font-medium text-gray-700 transition-colors duration-300 ease-out">Form Progress</h4>
                        <div className="space-y-1">
                          <div className="flex items-center justify-between text-xs">
                            <span className="text-gray-600 transition-colors duration-300 ease-out">Event Details</span>
                            <span className={`w-2 h-2 rounded-full transition-all duration-300 ease-out ${formData.title && formData.description ? 'bg-green-500 scale-110' : 'bg-gray-300'}`}></span>
                          </div>
                          <div className="flex items-center justify-between text-xs">
                            <span className="text-gray-600 transition-colors duration-300 ease-out">Date & Time</span>
                            <span className={`w-2 h-2 rounded-full transition-all duration-300 ease-out ${formData.start_time ? 'bg-green-500 scale-110' : 'bg-gray-300'}`}></span>
                          </div>
                          <div className="flex items-center justify-between text-xs">
                            <span className="text-gray-600 transition-colors duration-300 ease-out">Recurrence</span>
                            <span className={`w-2 h-2 rounded-full transition-all duration-300 ease-out ${!formData.is_recurring || formData.recurrence_pattern ? 'bg-green-500 scale-110' : 'bg-gray-300'}`}></span>
                          </div>
                          <div className="flex items-center justify-between text-xs">
                            <span className="text-gray-600 transition-colors duration-300 ease-out">Locations</span>
                            <span className={`w-2 h-2 rounded-full transition-all duration-300 ease-out ${!showLocationFields || (formData.source_location.name || formData.destination_location.name) ? 'bg-green-500 scale-110' : 'bg-gray-300'}`}></span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </Card.Content>
                </Card>
              </div>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CreateEventPage; 