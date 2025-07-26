import React from 'react';

const LoadingSpinner = ({ size = 'large', text = 'Loading...' }) => {
  const sizeClasses = {
    small: 'w-6 h-6',
    medium: 'w-8 h-8',
    large: 'w-12 h-12'
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-50">
      <div className="text-center">
        <div className={`${sizeClasses[size]} mx-auto mb-4 animate-spin rounded-full border-4 border-gray-200 border-t-primary-500`}></div>
        <p className="text-gray-600 text-lg">{text}</p>
      </div>
    </div>
  );
};

export default LoadingSpinner; 