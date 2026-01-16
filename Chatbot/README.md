# Web Page Chatbot Assistant

A comprehensive chatbot widget with RTL support, interactive components, and LLM integration.

## Features

- **Positioning**: Bottom-left corner docking with expand/collapse functionality
- **RTL Support**: Automatic Hebrew/Arabic RTL and English LTR text alignment
- **Interactive Elements**: Dropdowns, selection boxes, and buttons
- **Rich Media**: Text formatting, image upload, and embedded images
- **LLM Integration**: FastAPI backend connection
- **Session Management**: Chat history maintenance
- **Responsive Design**: Desktop and mobile support

## Tech Stack

### Frontend
- **Framework**: React with TypeScript
- **Styling**: Tailwind CSS
- **Build Tool**: Vite
- **HTTP Client**: Axios

### Backend
- **Framework**: FastAPI (Python)
- **Database**: SQLite with SQLAlchemy
- **Session Management**: In-memory storage
- **CORS**: FastAPI CORS middleware

## Project Structure

```
chatbot-assistant/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatWidget.tsx
│   │   │   ├── ChatWindow.tsx
│   │   │   ├── MessageList.tsx
│   │   │   ├── MessageInput.tsx
│   │   │   ├── InteractiveElements.tsx
│   │   │   └── FloatingButton.tsx
│   │   ├── hooks/
│   │   │   ├── useChat.ts
│   │   │   └── useRTL.ts
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── types/
│   │   │   └── chat.ts
│   │   ├── utils/
│   │   │   └── rtl.ts
│   │   ├── styles/
│   │   │   └── globals.css
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── tailwind.config.js
│   ├── vite.config.ts
│   └── tsconfig.json
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── chat_service.py
│   │   │   └── llm_service.py
│   │   └── routers/
│   │       ├── __init__.py
│   │       └── chat.py
│   ├── requirements.txt
│   └── run.py
└── README.md
```

## Demo Features

### 🌐 RTL Language Support
- **Automatic Detection**: Detects Hebrew, Arabic, Persian, and Urdu text
- **Dynamic Layout**: Text direction and UI elements adjust automatically
- **Unicode Support**: Full support for RTL character ranges

### 🎯 Interactive Elements
- **Button Options**: Multiple choice selections with custom actions
- **Dropdown Menus**: Expandable option lists for complex choices
- **Rich Responses**: Support for text, images, and interactive components

### 💬 Advanced Chat Features
- **Session Management**: Persistent chat history with localStorage
- **File Upload**: Support for images and documents (PNG, JPG, PDF, DOC)
- **Real-time Typing**: Loading indicators and smooth animations
- **Error Handling**: Graceful error recovery with retry options

### 🎨 Customizable Design
- **Responsive Layout**: Works on desktop and mobile devices
- **Custom Theming**: Configurable colors and positioning
- **Smooth Animations**: Slide-up, fade-in, and bounce effects
- **Accessibility**: ARIA labels and keyboard navigation support

## Quick Start

### Backend Setup (FastAPI)
```bash
cd backend
pip install -r requirements.txt
python run.py
```
Server runs at `http://localhost:8000` with automatic API docs at `/docs`

### Frontend Setup (React + TypeScript)
```bash
cd frontend
npm install
npm run dev
```
Demo app runs at `http://localhost:3000`

## API Endpoints

- `POST /api/chat/session` - Create new chat session
- `POST /api/chat/message` - Send message and get bot response
- `GET /api/chat/history/{session_id}` - Retrieve chat history
- `DELETE /api/chat/session/{session_id}` - Delete session
- `POST /api/chat/cleanup` - Clean up old sessions

## Demo Responses

The backend includes demo responses with:
- **English/Hebrew** language detection and responses
- **Interactive buttons** for common actions (Help, Services, Contact)
- **Dropdown menus** for FAQ, tutorials, and support options
- **Image responses** with placeholder images
- **Multi-step conversations** with context awareness

### Try These Messages:
- English: "Hello", "Help me", "What services do you offer?"
- Hebrew: "שלום", "עזרה", "איך אני יכול לעזור?"

## Integration

### React Component
```tsx
import { ChatWidget } from './components/ChatWidget';

<ChatWidget
  position="bottom-left"
  primaryColor="#3b82f6"
  apiBaseUrl="http://localhost:8000"
/>
```

### Standalone Widget
```html
<div id="chatbot-widget"></div>
<script src="chatbot-widget.js"></script>
<script>
  ChatbotWidget.init({
    containerId: 'chatbot-widget',
    position: 'bottom-left',
    primaryColor: '#3b82f6'
  });
</script>
```

## Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `position` | `'bottom-left' \| 'bottom-right'` | `'bottom-left'` | Widget position |
| `primaryColor` | `string` | `'#3b82f6'` | Theme color |
| `apiBaseUrl` | `string` | `'http://localhost:8000'` | Backend URL |
| `theme` | `'light' \| 'dark'` | `'light'` | Color theme |

## Documentation

- **[Integration Guide](INTEGRATION_GUIDE.md)** - Complete setup and customization guide
- **[API Documentation](http://localhost:8000/docs)** - Interactive API documentation
- **[Component Documentation](frontend/src/components/)** - React component details

## Architecture

### Backend (Python FastAPI)
- **FastAPI Framework**: High-performance async API
- **Modular Services**: Separate LLM and chat services
- **Session Management**: In-memory session storage
- **CORS Support**: Cross-origin request handling
- **Demo LLM**: Predefined responses with language detection

### Frontend (React TypeScript)
- **React 18**: Modern React with hooks and TypeScript
- **Tailwind CSS**: Utility-first styling with custom animations
- **Vite**: Fast build tool and development server
- **Axios**: HTTP client with error handling
- **Custom Hooks**: Reusable chat logic and RTL detection

## File Structure

```
chatbot-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── schemas.py           # Pydantic models
│   │   ├── services/
│   │   │   ├── llm_service.py   # Demo LLM with responses
│   │   │   └── chat_service.py  # Session management
│   │   └── routers/
│   │       └── chat.py          # API endpoints
│   ├── requirements.txt         # Python dependencies
│   └── run.py                   # Server startup
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── hooks/               # Custom React hooks
│   │   ├── services/            # API integration
│   │   ├── types/               # TypeScript definitions
│   │   ├── utils/               # RTL detection utilities
│   │   └── styles/              # Global CSS styles
│   ├── package.json             # Node dependencies
│   └── vite.config.ts           # Build configuration
└── INTEGRATION_GUIDE.md         # Setup instructions
```

## Deployment

### Production Backend
```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

### Production Frontend
```bash
npm run build
npm run preview
```

## Browser Support

- **Modern Browsers**: Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
- **Mobile Support**: iOS Safari, Chrome Mobile, Samsung Internet
- **RTL Support**: All browsers with Unicode RTL character support

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with both English and RTL languages
5. Submit a pull request

## License

This project is provided as-is for educational and integration purposes. Modify and customize as needed for your specific requirements.
