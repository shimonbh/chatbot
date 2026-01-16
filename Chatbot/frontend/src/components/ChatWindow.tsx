import React from 'react';
import { X, Minimize2 } from 'lucide-react';
import { MessageList } from './MessageList';
import { MessageInput } from './MessageInput';
import { useChat } from '../hooks/useChat';

interface ChatWindowProps {
  isOpen: boolean;
  onClose: () => void;
  onMinimize?: () => void;
  position?: 'bottom-left' | 'bottom-right';
}

export const ChatWindow: React.FC<ChatWindowProps> = ({
  isOpen,
  onClose,
  onMinimize,
  position = 'bottom-left',
}) => {
  const {
    messages,
    isLoading,
    error,
    sendMessage,
    selectOption,
    clearChat,
  } = useChat();

  const positionClasses = {
    'bottom-left': 'bottom-20 left-4',
    'bottom-right': 'bottom-20 right-4',
  };

  if (!isOpen) return null;

  return (
    <div
      className={`
        fixed ${positionClasses[position]} z-40
        w-80 sm:w-96 h-96 sm:h-[500px]
        bg-white rounded-lg shadow-2xl border border-gray-200
        flex flex-col animate-slide-up
      `}
    >
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-200 bg-primary-600 text-white rounded-t-lg">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-white bg-opacity-20 rounded-full flex items-center justify-center">
            <span className="text-sm font-semibold">AI</span>
          </div>
          <div>
            <h3 className="font-semibold text-sm">Assistant</h3>
            <p className="text-xs opacity-90">
              {isLoading ? 'Typing...' : 'Online'}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-1">
          {onMinimize && (
            <button
              onClick={onMinimize}
              className="p-1 hover:bg-white hover:bg-opacity-20 rounded transition-colors"
              aria-label="Minimize chat"
            >
              <Minimize2 className="w-4 h-4" />
            </button>
          )}
          
          <button
            onClick={onClose}
            className="p-1 hover:bg-white hover:bg-opacity-20 rounded transition-colors"
            aria-label="Close chat"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="p-3 bg-red-50 border-b border-red-200">
          <p className="text-sm text-red-600">{error}</p>
          <button
            onClick={clearChat}
            className="text-xs text-red-500 hover:text-red-700 underline mt-1"
          >
            Clear and retry
          </button>
        </div>
      )}

      {/* Messages */}
      <MessageList
        messages={messages}
        onOptionSelect={selectOption}
        isLoading={isLoading}
      />

      {/* Input */}
      <MessageInput
        onSendMessage={sendMessage}
        disabled={isLoading}
        placeholder="Type your message..."
      />
    </div>
  );
};
