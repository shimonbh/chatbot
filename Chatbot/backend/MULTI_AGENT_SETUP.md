# Multi-Agent System Setup Guide

This guide explains how to set up and use the enhanced chatbot backend with the multi-agent system powered by LangGraph and Google Gemini API.

## Overview

The multi-agent system consists of:

- **Manager Agent**: Orchestrates requests and coordinates between specialized agents
- **Customer Support Agent**: Handles general inquiries, policies, FAQ, and complaints
- **Catalog Search Agent**: Searches products and provides recommendations (RAG-powered)
- **Inventory Search Agent**: Checks stock availability and delivery information
- **Branch Information Agent**: Provides branch locations, hours, and services

## Prerequisites

1. Python 3.8 or higher
2. Google Gemini API key
3. All dependencies from `requirements.txt`

## Installation

1. **Install Dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Set up Environment Variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your Google Gemini API key:
   ```
   GOOGLE_API_KEY=your_actual_gemini_api_key_here
   ```

3. **Run the Application**
   ```bash
   python run.py
   ```

## API Endpoints

### Chat Endpoints

- `POST /api/chat/session` - Create a new chat session
- `POST /api/chat/message` - Send a message and get bot response
- `GET /api/chat/history/{session_id}` - Get chat history
- `DELETE /api/chat/session/{session_id}` - Delete a session
- `POST /api/chat/cleanup` - Cleanup old sessions

### System Monitoring

- `GET /api/chat/system/status` - Get multi-agent system status
- `GET /api/chat/system/health` - Health check for the system

## Usage Examples

### Basic Chat Interaction

```python
import requests

# Create a session
response = requests.post("http://localhost:8000/api/chat/session")
session_id = response.json()["session_id"]

# Send a message
message_data = {
    "session_id": session_id,
    "message": "I'm looking for a laptop for work",
    "selected_option": None
}
response = requests.post("http://localhost:8000/api/chat/message", json=message_data)
bot_response = response.json()
```

### Product Search Example

```python
# Search for products
message_data = {
    "session_id": session_id,
    "message": "Show me laptops under $1500",
    "selected_option": None
}
response = requests.post("http://localhost:8000/api/chat/message", json=message_data)
```

### Inventory Check Example

```python
# Check product availability
message_data = {
    "session_id": session_id,
    "message": "Is the Professional Laptop Pro 15 in stock?",
    "selected_option": None
}
response = requests.post("http://localhost:8000/api/chat/message", json=message_data)
```

### Branch Information Example

```python
# Find branch information
message_data = {
    "session_id": session_id,
    "message": "Find stores in Tel Aviv",
    "selected_option": None
}
response = requests.post("http://localhost:8000/api/chat/message", json=message_data)
```

## System Architecture

### Agent Flow

1. **User Message** → **Manager Agent**
2. **Manager Agent** analyzes the message and determines routing
3. **Specialized Agent(s)** process the request using appropriate tools
4. **Manager Agent** synthesizes responses if multiple agents are involved
5. **Response** is formatted and returned to the user

### Tools Integration

- **Catalog Search Tool**: RAG-powered product search with similarity matching
- **Inventory Search Tool**: Real-time stock checking across warehouses
- **Branch Search Tool**: Location-based branch information with current status

## Customization

### Adding New Agents

1. Create a new agent class inheriting from `BaseAgent`
2. Implement the required abstract methods
3. Register the agent with the Manager Agent
4. Add appropriate prompts to the `PromptManager`

### Modifying Prompts

Edit the prompts in `backend/app/agents/prompts.py`:

```python
from backend.app.agents.prompts import prompt_manager, AgentType

# Update a prompt
prompt_manager.update_prompt(
    AgentType.CUSTOMER_SUPPORT,
    "system_prompt",
    "Your new prompt here",
    language="en"
)
```

### Adding New Tools

1. Create tool classes in `backend/app/agents/tools.py`
2. Implement async methods for tool functionality
3. Register tools with appropriate agents

## Monitoring and Debugging

### System Status

Check system status:
```bash
curl http://localhost:8000/api/chat/system/status
```

### Health Check

Perform health check:
```bash
curl http://localhost:8000/api/chat/system/health
```

### Logs

The system uses Python's logging module. Set log level in `.env`:
```
LOG_LEVEL=DEBUG
```

## Fallback Mode

If the Gemini API key is not available or the system fails to initialize, the chatbot automatically falls back to the original demo mode with predefined responses.

## Multi-Language Support

The system supports both English and Hebrew:

- Automatic language detection based on input text
- Language-specific prompts for all agents
- Consistent language in responses

## Performance Considerations

- **Conversation History**: Limited to last 20 messages per session
- **Session Cleanup**: Automatic cleanup of sessions older than 24 hours
- **Concurrent Requests**: FastAPI handles multiple concurrent chat sessions
- **Tool Caching**: Consider implementing caching for frequently accessed data

## Troubleshooting

### Common Issues

1. **"System not initialized"**
   - Check if `GOOGLE_API_KEY` is set correctly
   - Verify API key has proper permissions

2. **"Agent not responding"**
   - Check network connectivity
   - Verify Gemini API quota and limits

3. **"Tool errors"**
   - Check mock data in tools.py
   - Verify database connections (when using real data)

### Debug Mode

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Production Deployment

### Security

- Use environment variables for sensitive data
- Implement proper authentication and authorization
- Set up CORS policies appropriately
- Use HTTPS in production

### Scaling

- Consider using Redis for session storage
- Implement database connections for real data
- Use load balancing for multiple instances
- Monitor API usage and implement rate limiting

### Database Integration

Replace mock data with real database connections:

1. Update `tools.py` to connect to your databases
2. Implement proper error handling and connection pooling
3. Add database migration scripts
4. Set up backup and recovery procedures

## Support

For issues and questions:

1. Check the logs for error messages
2. Verify environment configuration
3. Test with simple queries first
4. Check API documentation at `/docs` endpoint

## License

This multi-agent system is part of the chatbot project and follows the same licensing terms.
