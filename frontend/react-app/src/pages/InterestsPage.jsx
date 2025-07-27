import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import { 
  Music, 
  Camera, 
  Utensils, 
  Gamepad2, 
  Book, 
  Dumbbell,
  Car,
  Briefcase,
  Palette,
  TreePine,
  ShoppingBag,
  Users,
  Zap,
  Check
} from 'lucide-react';
import toast from 'react-hot-toast';

const InterestsPage = () => {
  const { user, updateUserInterests, userProfile, hasInterests } = useAuth();
  const navigate = useNavigate();
  const [selectedInterests, setSelectedInterests] = useState(new Set());
  const [isSaving, setIsSaving] = useState(false);
  const [isReadOnly, setIsReadOnly] = useState(false);

  // Initialize interests if user already has them
  React.useEffect(() => {
    if (hasInterests && userProfile?.interests) {
      setSelectedInterests(new Set(userProfile.interests));
      setIsReadOnly(true);
    }
  }, [hasInterests, userProfile]);

  const interestCategories = [
    {
      title: 'Entertainment & Culture',
      interests: [
        { id: 'music', name: 'Music & Concerts', icon: <Music className="w-6 h-6" />, color: 'primary' },
        { id: 'art', name: 'Arts & Museums', icon: <Palette className="w-6 h-6" />, color: 'secondary' },
        { id: 'photography', name: 'Photography', icon: <Camera className="w-6 h-6" />, color: 'accent' },
        { id: 'gaming', name: 'Gaming', icon: <Gamepad2 className="w-6 h-6" />, color: 'primary' },
        { id: 'reading', name: 'Books & Literature', icon: <Book className="w-6 h-6" />, color: 'secondary' }
      ]
    },
    {
      title: 'Lifestyle',
      interests: [
        { id: 'food', name: 'Food & Dining', icon: <Utensils className="w-6 h-6" />, color: 'accent' },
        { id: 'fitness', name: 'Fitness & Health', icon: <Dumbbell className="w-6 h-6" />, color: 'primary' },
        { id: 'shopping', name: 'Shopping', icon: <ShoppingBag className="w-6 h-6" />, color: 'secondary' },
        { id: 'nature', name: 'Nature & Outdoors', icon: <TreePine className="w-6 h-6" />, color: 'accent' }
      ]
    },
    {
      title: 'Professional & Social',
      interests: [
        { id: 'business', name: 'Business & Networking', icon: <Briefcase className="w-6 h-6" />, color: 'primary' },
        { id: 'community', name: 'Community Events', icon: <Users className="w-6 h-6" />, color: 'secondary' },
        { id: 'technology', name: 'Technology', icon: <Zap className="w-6 h-6" />, color: 'accent' },
        { id: 'transport', name: 'Transportation', icon: <Car className="w-6 h-6" />, color: 'primary' }
      ]
    }
  ];

  const toggleInterest = (interestId) => {
    // Don't allow changes if in read-only mode
    if (isReadOnly) {
      toast.error('Your interests have already been set. Contact support to make changes.');
      return;
    }

    const newSelected = new Set(selectedInterests);
    if (newSelected.has(interestId)) {
      newSelected.delete(interestId);
    } else {
      newSelected.add(interestId);
    }
    setSelectedInterests(newSelected);
  };

  const handleSave = async () => {
    if (selectedInterests.size < 3) {
      toast.error('Please select at least 3 interests');
      return;
    }

    setIsSaving(true);
    try {
      const interestsArray = Array.from(selectedInterests);
      await updateUserInterests(interestsArray);
      
      // Navigate to dashboard after successful save
      navigate('/dashboard');
    } catch (error) {
      console.error('Error saving interests:', error);
    } finally {
      setIsSaving(false);
    }
  };

  const getColorClasses = (color, isSelected) => {
    const baseClasses = 'transition-all duration-200';
    
    if (isSelected) {
      const selectedColors = {
        primary: 'bg-primary-500 text-white border-primary-500 shadow-medium',
        secondary: 'bg-secondary-500 text-white border-secondary-500 shadow-medium',
        accent: 'bg-accent-500 text-white border-accent-500 shadow-medium'
      };
      return `${baseClasses} ${selectedColors[color]}`;
    } else {
      const unselectedColors = {
        primary: 'bg-primary-50 text-primary-600 border-primary-200 hover:bg-primary-100',
        secondary: 'bg-secondary-50 text-secondary-600 border-secondary-200 hover:bg-secondary-100',
        accent: 'bg-accent-50 text-accent-600 border-accent-200 hover:bg-accent-100'
      };
      return `${baseClasses} ${unselectedColors[color]}`;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="w-16 h-16 gradient-bg rounded-2xl flex items-center justify-center mx-auto mb-6 shadow-strong">
            <Zap className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl md:text-4xl font-heading font-bold gradient-text mb-4">
            {isReadOnly ? 'Your Selected Interests' : 'Tell us about your interests'}
          </h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            {isReadOnly 
              ? 'Here are the interests you\'ve selected. These help us personalize your UrbanPulse AI experience with better recommendations and insights.'
              : 'Help us personalize your UrbanPulse AI experience by selecting the topics and activities that matter most to you. We\'ll use this to provide better recommendations and insights.'
            }
          </p>
        </div>

        {/* Read-only indicator */}
        {isReadOnly && (
          <div className="mb-6">
            <div className="max-w-2xl mx-auto bg-green-50 border border-green-200 rounded-lg p-4">
              <div className="flex items-center space-x-3">
                <div className="w-6 h-6 bg-green-100 rounded-full flex items-center justify-center">
                  <Check className="w-4 h-4 text-green-600" />
                </div>
                <div>
                  <h3 className="text-sm font-medium text-green-800">Interests Set Successfully</h3>
                  <p className="text-sm text-green-700">
                    Your preferences are being used to personalize your UrbanPulse AI experience.
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Progress Indicator */}
        <div className="mb-8">
          <div className="flex items-center justify-center space-x-2 text-sm text-gray-500">
            {isReadOnly ? (
              <>
                <span>You have selected {selectedInterests.size} interests</span>
                <div className="w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold bg-green-100 text-green-600">
                  ✓
                </div>
              </>
            ) : (
              <>
                <span>Select at least 3 interests to continue</span>
                <div className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${
                  selectedInterests.size >= 3 
                    ? 'bg-green-100 text-green-600' 
                    : 'bg-gray-100 text-gray-500'
                }`}>
                  {selectedInterests.size}
                </div>
              </>
            )}
          </div>
        </div>

        {/* Interest Categories */}
        <div className="space-y-8 mb-12">
          {interestCategories.map((category, categoryIndex) => (
            <Card key={categoryIndex}>
              <Card.Header>
                <Card.Title>{category.title}</Card.Title>
              </Card.Header>
              <Card.Content>
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                  {category.interests.map((interest) => {
                    const isSelected = selectedInterests.has(interest.id);
                    return (
                      <button
                        key={interest.id}
                        onClick={() => toggleInterest(interest.id)}
                        className={`relative p-4 rounded-xl border-2 text-left ${getColorClasses(interest.color, isSelected)} ${
                          isReadOnly ? 'cursor-default opacity-75' : 'cursor-pointer hover:scale-105'
                        } transition-transform duration-200`}
                        disabled={isReadOnly}
                      >
                        <div className="flex items-center space-x-3">
                          <div className="flex-shrink-0">
                            {interest.icon}
                          </div>
                          <div className="flex-1 min-w-0">
                            <h3 className="font-medium text-sm">{interest.name}</h3>
                          </div>
                          {isSelected && (
                            <div className="flex-shrink-0">
                              <Check className="w-5 h-5" />
                            </div>
                          )}
                        </div>
                      </button>
                    );
                  })}
                </div>
              </Card.Content>
            </Card>
          ))}
        </div>

        {/* Action Buttons */}
        <div className="text-center space-y-4">
          {isReadOnly ? (
            <>
              <Button
                onClick={() => navigate('/dashboard')}
                size="large"
                className="px-8"
              >
                Go to Dashboard
              </Button>
              
              <p className="text-sm text-gray-500">
                Your interests have been set and are being used to personalize your experience. 
                Contact support if you need to make changes.
              </p>
            </>
          ) : (
            <>
              <Button
                onClick={handleSave}
                loading={isSaving}
                disabled={selectedInterests.size < 3}
                size="large"
                className="px-8"
              >
                {isSaving ? 'Saving Your Preferences...' : 'Save & Continue to Dashboard'}
              </Button>
              
              <p className="text-sm text-gray-500">
                You can always change these preferences later in your profile settings.
              </p>
            </>
          )}
        </div>

        {/* Preview Section */}
        {selectedInterests.size > 0 && (
          <Card className="mt-8">
            <Card.Header>
              <Card.Title>Your Selected Interests</Card.Title>
              <Card.Description>
                Here's what you've chosen so far. We'll use these to personalize your experience.
              </Card.Description>
            </Card.Header>
            <Card.Content>
              <div className="flex flex-wrap gap-2">
                {Array.from(selectedInterests).map((interestId) => {
                  const interest = interestCategories
                    .flatMap(cat => cat.interests)
                    .find(int => int.id === interestId);
                  
                  if (!interest) return null;
                  
                  return (
                    <span
                      key={interestId}
                      className="inline-flex items-center space-x-2 px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-800"
                    >
                      <span className="text-gray-600">{interest.icon}</span>
                      <span>{interest.name}</span>
                    </span>
                  );
                })}
              </div>
            </Card.Content>
          </Card>
        )}
      </div>
    </div>
  );
};

export default InterestsPage; 