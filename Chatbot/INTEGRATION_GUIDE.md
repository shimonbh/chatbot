# Chatbot Widget Integration Guide

This guide explains how to integrate the chatbot widget into any website with RTL support and interactive elements.

## Quick Start

### 1. Backend Setup

First, set up the FastAPI backend:

```bash
# Navigate to backend directory
cd backend

# Install dependencies
pip install -r requirements.txt

# Run the server
python run.py
```

The backend will be available at `http://localhost:8000`

### 2. Frontend Setup

Set up the React frontend:

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Integration Methods

### Method 1: React Component Integration

If your website uses React, you can directly import and use the ChatWidget component:

```tsx
import { ChatWidget } from './components/ChatWidget';

function App() {
  return (
    <div>
      {/* Your existing content */}
      
      <ChatWidget
        position="bottom-left"
        theme="light"
        primaryColor="#3b82f6"
        apiBaseUrl="http://localhost:8000"
      />
    </div>
  );
}
```

### Method 2: Standalone Widget (Any Website)

For non-React websites, build the widget as a standalone script:

```bash
cd frontend
npm run build
```

Then include in your HTML:

```html
<!DOCTYPE html>
<html>
<head>
  <title>Your Website</title>
  <link rel="stylesheet" href="path/to/chatbot-widget.css">
</head>
<body>
  <!-- Your existing content -->
  
  <div id="chatbot-widget"></div>
  <script src="path/to/chatbot-widget.js"></script>
  <script>
    // Initialize the chatbot
    ChatbotWidget.init({
      containerId: 'chatbot-widget',
      position: 'bottom-left',
      primaryColor: '#3b82f6',
      apiBaseUrl: 'http://localhost:8000'
    });
  </script>
</body>
</html>
```

## Configuration Options

### ChatWidget Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `position` | `'bottom-left' \| 'bottom-right'` | `'bottom-left'` | Position of the floating button |
| `theme` | `'light' \| 'dark'` | `'light'` | Color theme (future feature) |
| `primaryColor` | `string` | `'#3b82f6'` | Primary color for the widget |
| `apiBaseUrl` | `string` | `'http://localhost:8000'` | Backend API base URL |
| `rtlLanguages` | `string[]` | `['he', 'ar', 'fa', 'ur']` | Supported RTL languages |

### Example Configurations

#### Hebrew/Arabic Support
```tsx
<ChatWidget
  position="bottom-right"
  primaryColor="#10b981"
  rtlLanguages={['he', 'ar']}
/>
```

#### Custom Branding
```tsx
<ChatWidget
  position="bottom-left"
  primaryColor="#7c3aed"
  theme="light"
/>
```

## API Integration

### Backend API Endpoints

The chatbot connects to these FastAPI endpoints:

- `POST /api/chat/session` - Create new chat session
- `POST /api/chat/message` - Send message and get response
- `GET /api/chat/history/{session_id}` - Get chat history
- `DELETE /api/chat/session/{session_id}` - Delete session
- `POST /api/chat/cleanup` - Cleanup old sessions

### Custom LLM Integration

To integrate with your own LLM service, modify `backend/app/services/llm_service.py`:

```python
class LLMService:
    async def process_message(self, message: str, session_id: str, 
                            selected_option: Optional[str] = None) -> BotResponse:
        # Replace with your LLM API call
        response = await your_llm_api.generate_response(message)
        
        return BotResponse(
            text=response.text,
            images=response.images,
            options=response.options,
            session_id=session_id,
            timestamp=datetime.now(),
            message_type=response.type
        )
```

## RTL Language Support

The widget automatically detects RTL languages and adjusts:

### Supported RTL Languages
- Hebrew (he)
- Arabic (ar)
- Persian/Farsi (fa)
- Urdu (ur)

### RTL Detection
The widget uses Unicode character ranges to detect RTL text:
- Hebrew: `\u0590-\u05FF`
- Arabic: `\u0600-\u06FF`

### Custom RTL Detection
```typescript
import { detectTextDirection } from './utils/rtl';

const direction = detectTextDirection("שלום עולם"); // Returns 'rtl'
const direction = detectTextDirection("Hello world"); // Returns 'ltr'
```

## Interactive Elements

### Button Options
```json
{
  "text": "Bot response text",
  "options": [
    {
      "id": "help",
      "text": "Get Help",
      "value": "help"
    },
    {
      "id": "contact",
      "text": "Contact Us", 
      "value": "contact"
    }
  ]
}
```

### Dropdown Options
```json
{
  "text": "Please select an option:",
  "dropdown_options": [
    {
      "id": "faq",
      "text": "FAQ",
      "value": "faq"
    },
    {
      "id": "support",
      "text": "Technical Support",
      "value": "support"
    }
  ]
}
```

## Styling and Customization

### CSS Custom Properties
```css
:root {
  --primary-color: #3b82f6;
  --chat-border-radius: 12px;
  --chat-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
}
```

### Custom Animations
The widget includes several built-in animations:
- `animate-slide-up` - Chat window opening
- `animate-bounce-in` - Button interactions
- `animate-fade-in` - Message appearances

## Deployment

### Production Backend
```bash
# Install production dependencies
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:8000
```

### Production Frontend
```bash
# Build for production
npm run build

# Serve static files
npm run preview
```

### Environment Variables
Create `.env` files for configuration:

Backend `.env`:
```
DATABASE_URL=sqlite:///./chatbot.db
CORS_ORIGINS=["http://localhost:3000", "https://yourdomain.com"]
```

Frontend `.env`:
```
VITE_API_BASE_URL=https://your-api-domain.com
```

## Security Considerations

### CORS Configuration
Update `backend/app/main.py` for production:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specify actual domains
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)
```

### Rate Limiting
Consider adding rate limiting to prevent abuse:

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@router.post("/message")
@limiter.limit("10/minute")
async def send_message(request: Request, message: ChatMessage):
    # Your existing code
```

## Troubleshooting

### Common Issues

1. **CORS Errors**
   - Ensure backend CORS is configured for your domain
   - Check that API base URL is correct

2. **RTL Text Not Displaying Correctly**
   - Verify font supports RTL characters
   - Check CSS direction properties

3. **Interactive Elements Not Working**
   - Verify API response format matches expected schema
   - Check browser console for JavaScript errors

4. **Session Not Persisting**
   - Check localStorage is enabled
   - Verify session ID is being stored correctly

### Debug Mode
Enable debug logging:

```typescript
// In your API service
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add request/response interceptors for debugging
api.interceptors.request.use(request => {
  console.log('Starting Request', request);
  return request;
});
```

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Review the API documentation at `http://localhost:8000/docs`
3. Examine browser console for error messages
4. Test with the demo implementation first

## License

This chatbot widget is provided as-is for integration into your projects. Modify and customize as needed for your specific requirements.
