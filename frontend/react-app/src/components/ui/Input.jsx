import React from 'react';
import { clsx } from 'clsx';

const Input = React.forwardRef(({
  label,
  error,
  helper,
  className,
  icon,
  ...props
}, ref) => {
  const inputId = props.id || props.name;

  return (
    <div className="w-full animate-fade-in">
      {label && (
        <label 
          htmlFor={inputId} 
          className="block text-sm font-medium text-gray-700 mb-2 transition-colors duration-300 ease-out"
        >
          {label}
        </label>
      )}
      
      <div className="relative group">
        {icon && (
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none transition-all duration-300 ease-out group-hover:scale-110">
            <div className="text-gray-400 group-focus-within:text-primary-500 transition-colors duration-300 ease-out">
              {icon}
            </div>
          </div>
        )}
        
        <input
          ref={ref}
          id={inputId}
          className={clsx(
            'block w-full rounded-lg border border-gray-300 px-3 py-2.5 text-gray-900 placeholder-gray-500 transition-all duration-300 ease-out focus:border-primary-500 focus:ring-2 focus:ring-primary-500 focus:ring-offset-0 sm:text-sm hover:border-gray-400 hover:shadow-sm focus:shadow-md',
            icon && 'pl-10',
            error && 'border-red-300 focus:border-red-500 focus:ring-red-500',
            className
          )}
          {...props}
        />
      </div>
      
      {error && (
        <p className="mt-2 text-sm text-red-600 animate-slide-in">
          {error}
        </p>
      )}
      
      {helper && !error && (
        <p className="mt-2 text-sm text-gray-500 animate-slide-in">
          {helper}
        </p>
      )}
    </div>
  );
});

Input.displayName = 'Input';

export default Input; 