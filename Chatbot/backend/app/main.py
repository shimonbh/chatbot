from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .routers import chat

# Create FastAPI app
app = FastAPI(
    title="Chatbot Assistant API",
    description="A comprehensive chatbot API with RTL support and interactive elements",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Chatbot Assistant API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "create_session": "POST /api/chat/session",
            "send_message": "POST /api/chat/message",
            "get_history": "GET /api/chat/history/{session_id}",
            "delete_session": "DELETE /api/chat/session/{session_id}",
            "cleanup": "POST /api/chat/cleanup"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "chatbot-api"}
