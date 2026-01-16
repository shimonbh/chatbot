import axios from 'axios';
import { ChatMessage, BotResponse, ChatHistoryItem } from '../types/chat';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export class ChatAPI {
  static async createSession(): Promise<string> {
    const response = await api.post('/api/chat/session');
    return response.data.session_id;
  }

  static async sendMessage(message: ChatMessage): Promise<BotResponse> {
    const response = await api.post('/api/chat/message', message);
    return response.data;
  }

  static async getChatHistory(sessionId: string): Promise<ChatHistoryItem[]> {
    const response = await api.get(`/api/chat/history/${sessionId}`);
    return response.data;
  }

  static async deleteSession(sessionId: string): Promise<void> {
    await api.delete(`/api/chat/session/${sessionId}`);
  }

  static async cleanupSessions(hours: number = 24): Promise<void> {
    await api.post('/api/chat/cleanup', { hours });
  }
}

// Error handling interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error);
    
    if (error.response?.status === 404) {
      throw new Error('Session not found. Please refresh and try again.');
    }
    
    if (error.response?.status >= 500) {
      throw new Error('Server error. Please try again later.');
    }
    
    throw new Error(error.response?.data?.detail || 'An error occurred');
  }
);

export default api;
