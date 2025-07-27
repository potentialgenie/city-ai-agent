import React from 'react';
import { clsx } from 'clsx';

const Card = ({ children, className, hover = false, animate = false, ...props }) => {
  return (
    <div
      className={clsx(
        'rounded-xl bg-white p-6 border border-gray-100 transition-all duration-300 ease-out',
        hover ? 'shadow-soft hover:shadow-medium hover:-translate-y-1 hover:scale-[1.02]' : 'shadow-soft',
        animate && 'animate-fade-in',
        className
      )}
      {...props}
    >
      {children}
    </div>
  );
};

const CardHeader = ({ children, className, ...props }) => {
  return (
    <div className={clsx('mb-4 animate-slide-in', className)} {...props}>
      {children}
    </div>
  );
};

const CardTitle = ({ children, className, ...props }) => {
  return (
    <h3 className={clsx('text-lg font-semibold text-gray-900 font-heading transition-colors duration-300 ease-out', className)} {...props}>
      {children}
    </h3>
  );
};

const CardDescription = ({ children, className, ...props }) => {
  return (
    <p className={clsx('text-sm text-gray-600 transition-colors duration-300 ease-out', className)} {...props}>
      {children}
    </p>
  );
};

const CardContent = ({ children, className, ...props }) => {
  return (
    <div className={clsx('animate-scale-in', className)} {...props}>
      {children}
    </div>
  );
};

Card.Header = CardHeader;
Card.Title = CardTitle;
Card.Description = CardDescription;
Card.Content = CardContent;

export default Card; 