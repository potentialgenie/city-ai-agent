import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './contexts/AuthContext';
import LoadingSpinner from './components/LoadingSpinner';
import Navbar from './components/Navbar';
import HomePage from './pages/HomePage';
import LoginPage from './pages/LoginPage';
import DashboardPage from './pages/DashboardPage';
import ProfilePage from './pages/ProfilePage';
import InterestsPage from './pages/InterestsPage';
import CreateEventPage from './pages/CreateEventPage';
import MoodMapPage from './pages/MoodMapPage';
import toast from 'react-hot-toast';

// Protected Route Component that checks for interests
const ProtectedRoute = ({ children, requiresInterests = true }) => {
  const { user, hasInterests, loading } = useAuth();
  
  if (loading) {
    return <LoadingSpinner />;
  }
  
  if (!user) {
    return <Navigate to="/login" />;
  }
  
  // If route requires interests but user doesn't have them, redirect to interests page
  if (requiresInterests && !hasInterests) {
    return <Navigate to="/interests" />;
  }
  
  return children;
};

// Public Route Component (redirect if already logged in)
const PublicRoute = ({ children }) => {
  const { user, hasInterests, loading, userProfile } = useAuth();
  
  if (loading) {
    return <LoadingSpinner />;
  }
  
  if (user) {
    // Check if user has interests from userProfile (more reliable than hasInterests state)
    const userHasInterests = userProfile?.interests && userProfile.interests.length > 0;
    
    // Use userProfile check as fallback if hasInterests state is not yet updated
    const shouldGoToDashboard = hasInterests || userHasInterests;
    return <Navigate to={shouldGoToDashboard ? "/dashboard" : "/interests"} />;
  }
  
  return children;
};

function App() {
  const { user, loading } = useAuth();

  if (loading) {
    return <LoadingSpinner />;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {user && <Navbar />}
      
      <main className={user ? 'pt-16' : ''}>
        <Routes>
          {/* Public Routes */}
          <Route 
            path="/" 
            element={
              <PublicRoute>
                <HomePage />
              </PublicRoute>
            } 
          />
          <Route 
            path="/login" 
            element={
              <PublicRoute>
                <LoginPage />
              </PublicRoute>
            } 
          />
          
          {/* Interests Route (protected but doesn't require existing interests) */}
          <Route 
            path="/interests" 
            element={
              <ProtectedRoute requiresInterests={false}>
                <InterestsPage />
              </ProtectedRoute>
            } 
          />
          
          {/* Protected Routes (require interests) */}
          <Route 
            path="/dashboard" 
            element={
              <ProtectedRoute requiresInterests={true}>
                <DashboardPage />
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/profile" 
            element={
              <ProtectedRoute requiresInterests={true}>
                <ProfilePage />
              </ProtectedRoute>
            } 
          />
          
          {/* Create Event Route */}
          <Route 
            path="/create-event" 
            element={
              <ProtectedRoute requiresInterests={true}>
                <CreateEventPage />
              </ProtectedRoute>
            } 
          />
          
          {/* Mood Map Route */}
          <Route 
            path="/mood-map" 
            element={
              <ProtectedRoute requiresInterests={true}>
                <MoodMapPage />
              </ProtectedRoute>
            } 
          />
          
          {/* Fallback */}
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </main>
    </div>
  );
}

export default App; 