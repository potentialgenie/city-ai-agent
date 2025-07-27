import React, { createContext, useContext, useEffect, useState } from 'react';
import { 
  onAuthStateChanged, 
  signInWithPopup,
  signOut
} from 'firebase/auth';
import { auth, googleProvider } from '../lib/firebase';
import { apiService } from '../lib/api';
import toast from 'react-hot-toast';

const AuthContext = createContext({});

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [userProfile, setUserProfile] = useState(null);
  const [hasInterests, setHasInterests] = useState(false);

  useEffect(() => {
    if (!auth) {
      console.warn('Firebase Auth not available - running in development mode');
      setLoading(false);
      return;
    }

    const unsubscribe = onAuthStateChanged(auth, async (firebaseUser) => {
      try {
        if (firebaseUser) {
          setUser(firebaseUser);
          
          // Check if user exists in backend
          try {
            console.log('Checking if user exists in backend for UID:', firebaseUser.uid);
            const backendUser = await apiService.getUserProfile(firebaseUser.uid);
            
            if (!backendUser) {
              // User doesn't exist in backend, create them
              console.log('User not found in backend, creating new user...');
              const userData = {
                user_id: firebaseUser.uid,  // Pass Firebase UID
                username: firebaseUser.displayName || firebaseUser.email.split('@')[0],
                email: firebaseUser.email,
                interests: []
              };
              
              try {
                const createdUser = await apiService.createUser(userData);
                console.log('User successfully created in backend:', createdUser);
                setUserProfile(userData);
                setHasInterests(false);
                toast.success('Welcome! Please select your interests to get started.');
              } catch (userCreationError) {
                console.error('Error creating user in backend:', userCreationError);
                toast.error('Failed to create user profile');
              }
            } else {
              // User exists, check if they have interests
              console.log('User found in backend:', backendUser);
              setUserProfile(backendUser);
              const hasInterestsValue = backendUser.interests && backendUser.interests.length > 0;
              setHasInterests(hasInterestsValue);
              
              // If user has interests, show success message
              if (hasInterestsValue) {
                toast.success('Welcome back!');
              }
            }
          } catch (profileError) {
            // Handle backend errors gracefully - don't show toast for expected 404s
            console.error('Error fetching user profile:', profileError);
            
            // Only show error toast for non-404 errors
            if (!profileError.message?.includes('User not found') && !profileError.message?.includes('404')) {
              toast.error('Please select your interests to get started');
            }
          }
        } else {
          setUser(null);
          setUserProfile(null);
          setHasInterests(false);
        }
      } catch (authError) {
        // Only show authentication errors for actual auth problems
        console.error('Firebase authentication error:', authError);
        toast.error('Firebase authentication error occurred');
      } finally {
        setLoading(false);
      }
    });

    return () => unsubscribe();
  }, []);

  // Sign in with Google
  const loginWithGoogle = async () => {
    if (!auth || !googleProvider) {
      toast.error('Google authentication not available');
      throw new Error('Firebase Auth not available');
    }

    try {
      const result = await signInWithPopup(auth, googleProvider);
      toast.success('Signed in successfully!');
      return result;
    } catch (error) {
      if (error.code !== 'auth/popup-closed-by-user') {
        const errorMessage = getAuthErrorMessage(error.code);
        toast.error(errorMessage);
      }
      throw error;
    }
  };

  // Update user interests
  const updateUserInterests = async (interests) => {
    if (!user) throw new Error('No user logged in');
    
    try {
      const updatedUser = await apiService.updateUserProfile(user.uid, { interests });
      setUserProfile(updatedUser);
      setHasInterests(interests && interests.length > 0);
      toast.success('Interests updated successfully!');
      return updatedUser;
    } catch (error) {
      toast.error('Failed to update interests');
      throw error;
    }
  };

  // Sign out
  const logout = async () => {
    if (!auth) {
      toast.error('Authentication not available');
      throw new Error('Firebase Auth not available');
    }

    try {
      await signOut(auth);
      toast.success('Signed out successfully');
    } catch (error) {
      toast.error('Error signing out');
      throw error;
    }
  };

  // Helper function for error messages
  const getAuthErrorMessage = (errorCode) => {
    switch (errorCode) {
      case 'auth/popup-blocked':
        return 'Popup was blocked. Please allow popups and try again.';
      case 'auth/operation-not-allowed':
        return 'Google sign-in is not enabled.';
      case 'auth/network-request-failed':
        return 'Network error. Please check your connection.';
      default:
        return 'An error occurred. Please try again.';
    }
  };

  const value = {
    user,
    userProfile,
    hasInterests,
    loading,
    loginWithGoogle,
    updateUserInterests,
    logout
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}; 