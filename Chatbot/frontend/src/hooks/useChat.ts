import { useState, useCallback, useEffect } from 'react';
import { ChatAPI } from '../services/api';
import { ChatHistoryItem, BotResponse, InteractiveOption } from '../types/chat';

export const useChat = () => {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatHistoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Initialize session
  const initializeSession = useCallback(async () => {
    try {
      const newSessionId = await ChatAPI.createSession();
      setSessionId(newSessionId);
      
      // Store session in localStorage
      localStorage.setItem('chatbot_session_id', newSessionId);
      
      return newSessionId;
    } catch (err) {
      setError('Failed to initialize chat session');
      console.error('Session initialization error:', err);
      return null;
    }
  }, []);

  // Send message
  const sendMessage = useCallback(async (
    message: string, 
    selectedOption?: string
  ): Promise<BotResponse | null> => {
    if (!sessionId) {
      setError('No active session');
      return null;
    }

    setIsLoading(true);
    setError(null);

    try {
      // Add user message to local state immediately
      const userMessage: ChatHistoryItem = {
        type: 'user',
        content: message,
        selected_option: selectedOption,
        timestamp: new Date().toISOString(),
      };
      
      setMessages(prev => [...prev, userMessage]);

      // Send to API
      const response = await ChatAPI.sendMessage({
        message,
        session_id: sessionId,
        selected_option: selectedOption,
      });

      // Add bot response to local state
      const botMessage: ChatHistoryItem = {
        type: 'bot',
        content: response.text,
        images: response.images,
        options: response.options,
        dropdown_options: response.dropdown_options,
        message_type: response.message_type,
        timestamp: response.timestamp,
      };

      setMessages(prev => [...prev, botMessage]);
      
      return response;
    } catch (err: any) {
      setError(err.message || 'Failed to send message');
      console.error('Send message error:', err);
      return null;
    } finally {
      setIsLoading(false);
    }
  }, [sessionId]);

  // Handle option selection
  const selectOption = useCallback(async (option: InteractiveOption) => {
    return await sendMessage(option.text, option.value);
  }, [sendMessage]);

  // Clear chat
  const clearChat = useCallback(() => {
    setMessages([]);
    setError(null);
  }, []);

  // Load chat history
  const loadChatHistory = useCallback(async (sessionId: string) => {
    try {
      const history = await ChatAPI.getChatHistory(sessionId);
      setMessages(history);
    } catch (err) {
      console.error('Failed to load chat history:', err);
    }
  }, []);

  // Initialize on mount
  useEffect(() => {
    const storedSessionId = localStorage.getItem('chatbot_session_id');
    
    if (storedSessionId) {
      setSessionId(storedSessionId);
      loadChatHistory(storedSessionId);
    } else {
      initializeSession();
    }
  }, [initializeSession, loadChatHistory]);

  return {
    sessionId,
    messages,
    isLoading,
    error,
    sendMessage,
    selectOption,
    clearChat,
    initializeSession,
  };
};
