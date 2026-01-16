import React, { useState, useRef, useEffect } from 'react';
import { Rnd } from 'react-rnd';
import axios from 'axios';
import { MessageCircle, X, Send } from 'lucide-react';
import './ChatWidget.css';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface Product {
  id: number;
  brand: string;
  category?: string;
  size_inch?: number;
  resolution?: string;
  price: number;
  image_url?: string;
}

const API_URL = 'http://localhost:8000/chat';

const ChatWidget: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', content: 'שלום! אני העוזר האישי שלך לקטלוג המוצרים. איך אני יכול לעזור לך היום?' }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [threadId, setThreadId] = useState<string | null>(null);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isOpen]);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setInput('');
    setIsLoading(true);

    try {
      const payload: { message: string; thread_id?: string } = {
        message: userMessage
      };

      if (threadId) {
        payload.thread_id = threadId;
      }

      const response = await axios.post(API_URL, payload);
      
      const { response: botResponse, thread_id } = response.data;
      
      if (thread_id) {
        setThreadId(thread_id);
      }

      setMessages(prev => [...prev, { role: 'assistant', content: botResponse }]);
    } catch (error) {
      console.error('Error sending message:', error);
      setMessages(prev => [...prev, { role: 'assistant', content: 'מצטער, הייתה שגיאה בתקשורת עם השרת.' }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Function to render text mixed with Carousel JSON
  const renderMessageContent = (content: string) => {
    const parts = content.split(/<CAROUSEL>([\s\S]*?)<\/CAROUSEL>/g);
    
    return parts.map((part, index) => {
      // If it looks like JSON array (starts with [), try to parse it
      if (part.trim().startsWith('[') && part.trim().endsWith(']')) {
        try {
          const products: Product[] = JSON.parse(part);
          return (
            <div key={index} className="product-carousel">
              {products.map((prod, pIndex) => (
                <div key={pIndex} className="product-card">
                  {prod.image_url ? (
                    <img src={prod.image_url} alt={prod.brand} className="product-image" 
                         onError={(e) => { (e.target as HTMLImageElement).src = 'https://via.placeholder.com/150?text=No+Image'; }} />
                  ) : (
                    <div className="product-image" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                      📺
                    </div>
                  )}
                  <div className="product-info">
                    <span className="product-brand">{prod.brand}</span>
                    <span className="product-model">{prod.category || 'Product'} {prod.size_inch ? `${prod.size_inch}"` : ''}</span>
                    <span className="product-price">${prod.price}</span>
                  </div>
                </div>
              ))}
            </div>
          );
        } catch (e) {
          // If parsing fails, just render text (fallback)
          return <span key={index}>{part}</span>;
        }
      }
      
      // Regular text
      return <span key={index} style={{ whiteSpace: 'pre-wrap' }}>{part}</span>;
    });
  };

  if (!isOpen) {
    return (
      <div className="chat-widget-container">
        <button className="chat-button" onClick={() => setIsOpen(true)}>
          <MessageCircle size={32} />
        </button>
      </div>
    );
  }

  return (
    <Rnd
      default={{
        x: window.innerWidth - 340,
        y: window.innerHeight - 520,
        width: 320,
        height: 500,
      }}
      minWidth={280}
      minHeight={300}
      bounds="window"
      className="chat-rnd-container"
      dragHandleClassName="chat-header"
    >
      <div className="chat-window" dir="rtl">
        <div className="chat-header">
          <div className="chat-actions">
            <button className="close-button" onClick={() => setIsOpen(false)}>
               <X size={20} />
            </button>
          </div>
          <span className="chat-title">עוזר קטלוג</span>
          <div style={{ width: 20 }}></div>
        </div>

        <div className="chat-messages">
          {messages.map((msg, index) => (
            <div key={index} className={`message ${msg.role}`}>
              {renderMessageContent(msg.content)}
            </div>
          ))}
          {isLoading && (
            <div className="message assistant">
              <span className="typing-indicator">מקליד...</span>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="chat-input-area">
          <button 
            className="send-button" 
            onClick={handleSend} 
            disabled={isLoading || !input.trim()}
          >
            <Send size={18} />
          </button>
          <input
            type="text"
            className="chat-input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="הקלד הודעה..."
            disabled={isLoading}
          />
        </div>
      </div>
    </Rnd>
  );
};

export default ChatWidget;
