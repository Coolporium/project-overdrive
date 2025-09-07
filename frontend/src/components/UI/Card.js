import React from 'react';

const Card = ({ 
  children, 
  className = '', 
  hover = false,
  gradient = false,
  padding = 'p-6'
}) => {
  const baseClasses = `bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 ${padding}`;
  const hoverClasses = hover ? 'hover:shadow-lg hover:-translate-y-1 transition-all duration-200' : '';
  const gradientClasses = gradient ? 'bg-gradient-to-br from-purple-50 to-pink-50 dark:from-purple-900/20 dark:to-pink-900/20' : '';

  return (
    <div className={`${baseClasses} ${hoverClasses} ${gradientClasses} ${className}`}>
      {children}
    </div>
  );
};

export default Card;