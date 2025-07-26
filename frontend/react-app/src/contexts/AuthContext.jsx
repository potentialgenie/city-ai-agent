import React, { createContext, useContext, useEffect, useState } from 'react';
import { 
  onAuthStateChanged, 
  signInWithEmailAndPassword, 
  createUserWithEmailAndPassword,
  signInWithPopup,
  signOut,
  updateProfile
} from 'firebase/auth';
import { doc, getDoc, setDoc } from 'firebase/firestore';
import { auth, db, googleProvider } from '../lib/firebase';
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

  useEffect(() => {
    // If Firebase auth is not available (development mode), just set loading to false
    if (!auth) {
      console.warn('Firebase Auth not available - running in development mode');
      setLoading(false);
      return;
    }

    const unsubscribe = onAuthStateChanged(auth, async (user) => {
      try {
        if (user && db) {
          // Create or update user document in Firestore
          const userRef = doc(db, 'users', user.uid);
          const userDoc = await getDoc(userRef);
          
          if (!userDoc.exists()) {
            await setDoc(userRef, {
              uid: user.uid,
              displayName: user.displayName || '',
              email: user.email,
              photoURL: user.photoURL || '',
              createdAt: new Date(),
              lastLogin: new Date(),
            }, { merge: true });
          } else {
            // Update last login
            await setDoc(userRef, {
              lastLogin: new Date(),
            }, { merge: true });
          }
        }
        setUser(user);
      } catch (error) {
        console.error('Error in auth state change:', error);
        toast.error('Authentication error occurred');
      } finally {
        setLoading(false);
      }
    });

    return () => unsubscribe();
  }, []);

  // Sign up with email and password
  const signup = async (email, password, displayName) => {
    if (!auth) {
      toast.error('Authentication not available in development mode');
      throw new Error('Firebase Auth not available');
    }

    try {
      const result = await createUserWithEmailAndPassword(auth, email, password);
      
      // Update the user profile with display name
      if (displayName) {
        await updateProfile(result.user, {
          displayName: displayName
        });
      }
      
      toast.success('Account created successfully!');
      return result;
    } catch (error) {
      const errorMessage = getAuthErrorMessage(error.code);
      toast.error(errorMessage);
      throw error;
    }
  };

  // Sign in with email and password
  const login = async (email, password) => {
    if (!auth) {
      toast.error('Authentication not available in development mode');
      throw new Error('Firebase Auth not available');
    }

    try {
      const result = await signInWithEmailAndPassword(auth, email, password);
      toast.success('Welcome back!');
      return result;
    } catch (error) {
      const errorMessage = getAuthErrorMessage(error.code);
      toast.error(errorMessage);
      throw error;
    }
  };

  // Sign in with Google
  const loginWithGoogle = async () => {
    if (!auth || !googleProvider) {
      toast.error('Google authentication not available in development mode');
      throw new Error('Firebase Auth not available');
    }

    try {
      const result = await signInWithPopup(auth, googleProvider);
      toast.success('Signed in with Google successfully!');
      return result;
    } catch (error) {
      if (error.code !== 'auth/popup-closed-by-user') {
        const errorMessage = getAuthErrorMessage(error.code);
        toast.error(errorMessage);
      }
      throw error;
    }
  };

  // Sign out
  const logout = async () => {
    if (!auth) {
      toast.error('Authentication not available in development mode');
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
      case 'auth/user-not-found':
        return 'No account found with this email address.';
      case 'auth/wrong-password':
        return 'Incorrect password. Please try again.';
      case 'auth/invalid-email':
        return 'Invalid email address.';
      case 'auth/user-disabled':
        return 'This account has been disabled.';
      case 'auth/too-many-requests':
        return 'Too many failed attempts. Please try again later.';
      case 'auth/invalid-credential':
        return 'Invalid email or password.';
      case 'auth/email-already-in-use':
        return 'An account with this email already exists.';
      case 'auth/weak-password':
        return 'Password should be at least 6 characters.';
      case 'auth/network-request-failed':
        return 'Network error. Please check your connection.';
      case 'auth/popup-blocked':
        return 'Popup was blocked. Please allow popups and try again.';
      case 'auth/operation-not-allowed':
        return 'This sign-in method is not enabled.';
      default:
        return 'An error occurred. Please try again.';
    }
  };

  const value = {
    user,
    loading,
    signup,
    login,
    loginWithGoogle,
    logout
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}; 