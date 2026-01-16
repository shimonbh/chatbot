import React, { useEffect, useRef } from 'react';
import { Bot, User } from 'lucide-react';
import { ChatHistoryItem } from '../types/chat';
import { getTextDirectionClass } from '../utils/rtl';
import { InteractiveElements } from './InteractiveElements';

interface MessageListProps {
  messages: ChatHistoryItem[];
  onOptionSelect: (option: any) => void;
  isLoading?: boolean;
}

export const MessageList: React.FC<MessageListProps> = ({
  messages,
  onOptionSelect,
  isLoading = false,
}) => {
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString([], {
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <div className="flex-1 overflow-y-auto p-4 space-y-4">
      {messages.length === 0 && !isLoading && (
        <div className="text-center text-gray-500 mt-8">
          <Bot className="w-12 h-12 mx-auto mb-4 text-gray-400" />
          <p>Start a conversation!</p>
          <p className="text-sm mt-1">
            Send a message to begin chatting with the assistant.
          </p>
        </div>
      )}

      {messages.map((message, index) => (
        <div
          key={index}
          className={`flex gap-3 ${
            message.type === 'user' ? 'flex-row-reverse' : 'flex-row'
          }`}
        >
          {/* Avatar */}
          <div
            className={`
              w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0
              ${
                message.type === 'user'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-200 text-gray-600'
              }
            `}
          >
            {message.type === 'user' ? (
              <User className="w-4 h-4" />
            ) : (
              <Bot className="w-4 h-4" />
            )}
          </div>

          {/* Message Content */}
          <div
            className={`
              flex-1 max-w-xs sm:max-w-sm md:max-w-md lg:max-w-lg
              ${message.type === 'user' ? 'text-right' : 'text-left'}
            `}
          >
            {/* Message Bubble */}
            <div
              className={`
                inline-block px-4 py-2 rounded-lg
                ${getTextDirectionClass(message.content)}
                ${
                  message.type === 'user'
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-100 text-gray-800'
                }
              `}
            >
              <p className="whitespace-pre-wrap break-words">
                {message.content}
              </p>

              {/* Selected Option Display */}
              {message.selected_option && (
                <div className="mt-2 text-xs opacity-75">
                  Selected: {message.selected_option}
                </div>
              )}
            </div>

            {/* Images */}
            {message.images && message.images.length > 0 && (
              <div className="mt-2 space-y-2">
                {message.images.map((imageUrl, imgIndex) => (
                  <img
                    key={imgIndex}
                    src={imageUrl}
                    alt={`Shared image ${imgIndex + 1}`}
                    className="max-w-full h-auto rounded-lg shadow-sm"
                    onError={(e) => {
                      const target = e.target as HTMLImageElement;
                      target.style.display = 'none';
                    }}
                  />
                ))}
              </div>
            )}

            {/* Interactive Elements */}
            {message.type === 'bot' && (
              <InteractiveElements
                options={message.options}
                dropdownOptions={message.dropdown_options}
                onOptionSelect={onOptionSelect}
                disabled={isLoading}
              />
            )}

            {/* Timestamp */}
            <div
              className={`
                text-xs text-gray-500 mt-1
                ${message.type === 'user' ? 'text-right' : 'text-left'}
              `}
            >
              {formatTimestamp(message.timestamp)}
            </div>
          </div>
        </div>
      ))}

      {/* Loading Indicator */}
      {isLoading && (
        <div className="flex gap-3">
          <div className="w-8 h-8 rounded-full bg-gray-200 text-gray-600 flex items-center justify-center flex-shrink-0">
            <Bot className="w-4 h-4" />
          </div>
          <div className="bg-gray-100 rounded-lg px-4 py-2">
            <div className="flex space-x-1">
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
            </div>
          </div>
        </div>
      )}

      <div ref={messagesEndRef} />
    </div>
  );
};
