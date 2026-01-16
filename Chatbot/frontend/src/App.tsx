import React from 'react';
import { ChatWidget } from './components/ChatWidget';
import './styles/globals.css';

function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Demo Page Content */}
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Chatbot Assistant Demo
          </h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Experience our intelligent chatbot with RTL support, interactive elements, 
            and seamless integration. Try sending messages in English or Hebrew!
          </p>
        </header>

        <div className="grid md:grid-cols-2 gap-8 mb-12">
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-semibold mb-4">Features</h2>
            <ul className="space-y-3 text-gray-700">
              <li className="flex items-center gap-2">
                <span className="w-2 h-2 bg-primary-500 rounded-full"></span>
                RTL/LTR text direction support
              </li>
              <li className="flex items-center gap-2">
                <span className="w-2 h-2 bg-primary-500 rounded-full"></span>
                Interactive buttons and dropdowns
              </li>
              <li className="flex items-center gap-2">
                <span className="w-2 h-2 bg-primary-500 rounded-full"></span>
                Image upload and display
              </li>
              <li className="flex items-center gap-2">
                <span className="w-2 h-2 bg-primary-500 rounded-full"></span>
                Session management
              </li>
              <li className="flex items-center gap-2">
                <span className="w-2 h-2 bg-primary-500 rounded-full"></span>
                Responsive design
              </li>
            </ul>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-semibold mb-4">Try These Messages</h2>
            <div className="space-y-3">
              <div className="p-3 bg-gray-50 rounded-lg">
                <p className="font-medium">English:</p>
                <p className="text-sm text-gray-600">"Hello" or "Help me"</p>
              </div>
              <div className="p-3 bg-gray-50 rounded-lg">
                <p className="font-medium">Hebrew:</p>
                <p className="text-sm text-gray-600 text-right">"שלום" או "עזרה"</p>
              </div>
              <div className="p-3 bg-gray-50 rounded-lg">
                <p className="font-medium">Services:</p>
                <p className="text-sm text-gray-600">"What services do you offer?"</p>
              </div>
            </div>
          </div>
        </div>

        <div className="text-center">
          <p className="text-gray-600 mb-4">
            Click the chat button in the bottom-left corner to start chatting!
          </p>
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-primary-50 text-primary-700 rounded-lg">
            <span className="w-3 h-3 bg-primary-500 rounded-full animate-pulse"></span>
            Chatbot is ready
          </div>
        </div>
      </div>

      {/* Chatbot Widget */}
      <ChatWidget
        position="bottom-left"
        theme="light"
        primaryColor="#3b82f6"
      />
    </div>
  );
}

export default App;
