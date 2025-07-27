import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import toast from 'react-hot-toast';
import { 
  Home, 
  BarChart3, 
  User, 
  Settings, 
  LogOut, 
  Menu, 
  X,
  Zap,
  Plus,
  Map
} from 'lucide-react';

const Navbar = () => {
  const { user, logout, hasInterests } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const navigation = [
    { name: 'Dashboard', href: '/dashboard', icon: Home, requiresInterests: true },
    { name: 'Create Event', href: '/create-event', icon: Plus, requiresInterests: true },
    { name: 'Mood Map', href: '/mood-map', icon: Map, requiresInterests: true },
    { name: 'Profile', href: '/profile', icon: User, requiresInterests: true },
    { name: 'Interests', href: '/interests', icon: Settings, requiresInterests: false },
  ];

  const handleNavigation = (href, requiresInterests) => {
    if (requiresInterests && !hasInterests) {
      toast.error('Please select your interests to access this feature');
      navigate('/interests');
      return;
    }
    navigate(href);
  };

  const handleLogout = async () => {
    try {
      await logout();
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-white/80 backdrop-blur-md border-b border-gray-200 animate-fade-in">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo */}
          <div className="flex items-center space-x-2 group">
            <div className="w-8 h-8 gradient-bg rounded-lg flex items-center justify-center transition-all duration-300 ease-out group-hover:scale-110 group-hover:rotate-3">
              <Zap className="w-5 h-5 text-white transition-transform duration-300 ease-out group-hover:scale-110" />
            </div>
            <span className="text-xl font-heading font-semibold gradient-text transition-all duration-300 ease-out group-hover:scale-105">
              UrbanPulse AI
            </span>
          </div>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center space-x-8">
            {navigation.map((item, index) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.href;
              return (
                <button
                  key={item.name}
                  onClick={() => handleNavigation(item.href, item.requiresInterests)}
                  className={`flex items-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-300 ease-out hover:scale-105 hover:-translate-y-0.5 ${
                    isActive
                      ? 'bg-primary-50 text-primary-600 border border-primary-200 shadow-soft'
                      : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
                  }`}
                  style={{ animationDelay: `${index * 0.1}s` }}
                >
                  <Icon className="w-4 h-4 transition-transform duration-300 ease-out group-hover:scale-110" />
                  <span>{item.name}</span>
                </button>
              );
            })}
          </div>

          {/* User Menu */}
          <div className="flex items-center space-x-4">
            {/* User Avatar & Info */}
            <div className="hidden md:flex items-center space-x-3 group">
              <div className="text-right">
                <p className="text-sm font-medium text-gray-900 transition-colors duration-300 ease-out group-hover:text-primary-600">
                  {user?.displayName || user?.email?.split('@')[0] || 'User'}
                </p>
                <p className="text-xs text-gray-500 transition-colors duration-300 ease-out group-hover:text-primary-500">
                  {user?.email}
                </p>
              </div>
              <img
                className="h-8 w-8 rounded-full ring-2 ring-white shadow-soft transition-all duration-300 ease-out group-hover:scale-110 group-hover:shadow-medium"
                src={user?.photoURL || `https://ui-avatars.com/api/?name=${encodeURIComponent(user?.displayName || user?.email || 'User')}&background=0ea5e9&color=fff`}
                alt="Profile"
              />
            </div>

            {/* Logout Button */}
            <button
              onClick={handleLogout}
              className="hidden md:flex items-center space-x-2 px-3 py-2 text-sm font-medium text-gray-600 hover:text-red-600 hover:bg-red-50 rounded-lg transition-all duration-300 ease-out hover:scale-105 hover:-translate-y-0.5 active:scale-95"
            >
              <LogOut className="w-4 h-4 transition-transform duration-300 ease-out group-hover:scale-110" />
              <span>Logout</span>
            </button>

            {/* Mobile Menu Button */}
            <button
              onClick={() => setIsMenuOpen(!isMenuOpen)}
              className="md:hidden p-2 rounded-lg text-gray-600 hover:text-gray-900 hover:bg-gray-50 transition-all duration-300 ease-out hover:scale-105 active:scale-95"
            >
              {isMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu */}
      {isMenuOpen && (
        <div className="md:hidden bg-white border-t border-gray-200 shadow-strong animate-slide-in">
          <div className="px-4 py-3 space-y-1">
            {/* User Info */}
            <div className="flex items-center space-x-3 p-3 bg-gray-50 rounded-lg mb-3 transition-all duration-300 ease-out hover:bg-gray-100">
              <img
                className="h-10 w-10 rounded-full transition-all duration-300 ease-out hover:scale-110"
                src={user?.photoURL || `https://ui-avatars.com/api/?name=${encodeURIComponent(user?.displayName || user?.email || 'User')}&background=0ea5e9&color=fff`}
                alt="Profile"
              />
              <div>
                <p className="text-sm font-medium text-gray-900 transition-colors duration-300 ease-out">
                  {user?.displayName || user?.email?.split('@')[0] || 'User'}
                </p>
                <p className="text-xs text-gray-500 transition-colors duration-300 ease-out">
                  {user?.email}
                </p>
              </div>
            </div>

            {/* Navigation Items */}
            {navigation.map((item, index) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.href;
              return (
                <button
                  key={item.name}
                  onClick={() => {
                    setIsMenuOpen(false);
                    handleNavigation(item.href, item.requiresInterests);
                  }}
                  className={`w-full flex items-center space-x-3 px-3 py-3 rounded-lg text-sm font-medium transition-all duration-300 ease-out hover:scale-105 active:scale-95 ${
                    isActive
                      ? 'bg-primary-50 text-primary-600'
                      : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
                  }`}
                  style={{ animationDelay: `${index * 0.1}s` }}
                >
                  <Icon className="w-5 h-5 transition-transform duration-300 ease-out group-hover:scale-110" />
                  <span>{item.name}</span>
                </button>
              );
            })}

            {/* Logout */}
            <button
              onClick={handleLogout}
              className="w-full flex items-center space-x-3 px-3 py-3 text-sm font-medium text-gray-600 hover:text-red-600 hover:bg-red-50 rounded-lg transition-all duration-300 ease-out hover:scale-105 active:scale-95"
            >
              <LogOut className="w-5 h-5 transition-transform duration-300 ease-out group-hover:scale-110" />
              <span>Logout</span>
            </button>
          </div>
        </div>
      )}
    </nav>
  );
};

export default Navbar; 