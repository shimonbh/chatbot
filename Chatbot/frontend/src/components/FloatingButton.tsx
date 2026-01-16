import React from 'react';
import { MessageCircle, X } from 'lucide-react';

interface FloatingButtonProps {
  isOpen: boolean;
  onClick: () => void;
  position?: 'bottom-left' | 'bottom-right';
  unreadCount?: number;
}

export const FloatingButton: React.FC<FloatingButtonProps> = ({
  isOpen,
  onClick,
  position = 'bottom-left',
  unreadCount = 0,
}) => {
  const positionClasses = {
    'bottom-left': 'bottom-4 left-4',
    'bottom-right': 'bottom-4 right-4',
  };

  return (
    <button
      onClick={onClick}
      className={`
        fixed ${positionClasses[position]} z-50
        w-14 h-14 rounded-full shadow-lg
        bg-primary-600 hover:bg-primary-700 text-white
        flex items-center justify-center
        transition-all duration-300 ease-in-out
        ${isOpen ? 'rotate-180' : 'hover:scale-110'}
        focus:outline-none focus:ring-4 focus:ring-primary-200
      `}
      aria-label={isOpen ? 'Close chat' : 'Open chat'}
    >
      {/* Unread Count Badge */}
      {unreadCount > 0 && !isOpen && (
        <div className="absolute -top-2 -right-2 w-6 h-6 bg-red-500 text-white text-xs rounded-full flex items-center justify-center animate-bounce">
          {unreadCount > 9 ? '9+' : unreadCount}
        </div>
      )}

      {/* Icon */}
      <div className="relative">
        {isOpen ? (
          <X className="w-6 h-6" />
        ) : (
          <MessageCircle className="w-6 h-6" />
        )}
      </div>

      {/* Pulse Animation for New Messages */}
      {unreadCount > 0 && !isOpen && (
        <div className="absolute inset-0 rounded-full bg-primary-600 animate-ping opacity-75"></div>
      )}
    </button>
  );
};
