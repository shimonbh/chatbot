import React, { useState } from 'react';
import { ChatWindow } from './ChatWindow';
import { FloatingButton } from './FloatingButton';
import { ChatWidgetProps } from '../types/chat';

export const ChatWidget: React.FC<ChatWidgetProps> = ({
  position = 'bottom-left',
  theme = 'light',
  primaryColor = '#3b82f6',
  apiBaseUrl,
}) => {
  const [isOpen, setIsOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);

  const handleToggle = () => {
    setIsOpen(!isOpen);
    if (!isOpen) {
      setUnreadCount(0); // Clear unread count when opening
    }
  };

  const handleClose = () => {
    setIsOpen(false);
  };

  // Apply custom primary color if provided
  React.useEffect(() => {
    if (primaryColor) {
      const root = document.documentElement;
      root.style.setProperty('--primary-color', primaryColor);
    }
  }, [primaryColor]);

  return (
    <>
      <FloatingButton
        isOpen={isOpen}
        onClick={handleToggle}
        position={position}
        unreadCount={unreadCount}
      />
      
      <ChatWindow
        isOpen={isOpen}
        onClose={handleClose}
        position={position}
      />
    </>
  );
};

// Default export for easy integration
export default ChatWidget;
