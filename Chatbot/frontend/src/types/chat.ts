export interface InteractiveOption {
  id: string;
  text: string;
  value: string;
}

export interface ChatMessage {
  message: string;
  session_id?: string;
  selected_option?: string;
  metadata?: Record<string, any>;
}

export interface BotResponse {
  text: string;
  images?: string[];
  options?: InteractiveOption[];
  dropdown_options?: InteractiveOption[];
  session_id: string;
  timestamp: string;
  message_type: 'text' | 'options' | 'dropdown';
}

export interface ChatHistoryItem {
  type: 'user' | 'bot';
  content: string;
  selected_option?: string;
  images?: string[];
  options?: InteractiveOption[];
  dropdown_options?: InteractiveOption[];
  message_type?: string;
  timestamp: string;
}

export interface ChatSession {
  session_id: string;
  messages: ChatHistoryItem[];
  created_at: string;
  last_activity: string;
}

export type TextDirection = 'ltr' | 'rtl';

export interface ChatWidgetProps {
  apiBaseUrl?: string;
  position?: 'bottom-left' | 'bottom-right';
  theme?: 'light' | 'dark';
  primaryColor?: string;
  rtlLanguages?: string[];
}
