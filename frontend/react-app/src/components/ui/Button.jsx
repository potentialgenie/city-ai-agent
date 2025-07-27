import React from 'react';
import { clsx } from 'clsx';

const Button = React.forwardRef(({
  children,
  className,
  variant = 'primary',
  size = 'medium',
  disabled = false,
  loading = false,
  icon,
  ...props
}, ref) => {
  const baseStyles = 'inline-flex items-center justify-center font-medium transition-all duration-300 ease-out focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-50 disabled:pointer-events-none hover:scale-105 active:scale-95 focus:scale-105';
  
  const variants = {
    primary: 'bg-primary-500 text-white hover:bg-primary-600 focus:ring-primary-500 shadow-soft hover:shadow-medium hover:-translate-y-0.5 active:translate-y-0',
    secondary: 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50 focus:ring-primary-500 shadow-soft hover:shadow-medium hover:-translate-y-0.5 active:translate-y-0',
    outline: 'border border-gray-300 bg-transparent text-gray-700 hover:bg-gray-50 focus:ring-primary-500 hover:-translate-y-0.5 active:translate-y-0',
    ghost: 'text-gray-700 hover:bg-gray-100 focus:ring-primary-500 hover:-translate-y-0.5 active:translate-y-0',
    danger: 'bg-red-500 text-white hover:bg-red-600 focus:ring-red-500 shadow-soft hover:shadow-medium hover:-translate-y-0.5 active:translate-y-0',
    success: 'bg-green-500 text-white hover:bg-green-600 focus:ring-green-500 shadow-soft hover:shadow-medium hover:-translate-y-0.5 active:translate-y-0',
  };
  
  const sizes = {
    small: 'px-3 py-1.5 text-sm rounded-md',
    medium: 'px-4 py-2 text-sm rounded-lg',
    large: 'px-6 py-3 text-base rounded-lg',
  };

  return (
    <button
      ref={ref}
      className={clsx(
        baseStyles,
        variants[variant],
        sizes[size],
        className
      )}
      disabled={disabled || loading}
      {...props}
    >
      {loading && (
        <div className="w-4 h-4 mr-2 animate-spin rounded-full border-2 border-transparent border-t-current"></div>
      )}
      {icon && !loading && (
        <div className="mr-2 transition-transform duration-300 ease-out group-hover:scale-110">
          {icon}
        </div>
      )}
      {children}
    </button>
  );
});

Button.displayName = 'Button';

export default Button; 