from fastapi import APIRouter, HTTPException
from typing import Dict, List
from ..schemas import ChatMessage, BotResponse
from ..services.chat_service import ChatService

router = APIRouter(prefix="/api/chat", tags=["chat"])

# Initialize services
chat_service = ChatService()

@router.post("/session", response_model=Dict[str, str])
async def create_session():
    """Create a new chat session"""
    session_id = chat_service.create_session()
    return {"session_id": session_id}

@router.post("/message", response_model=BotResponse)
async def send_message(message: ChatMessage):
    """Send a message and get bot response"""
    
    # Create session if not provided
    if not message.session_id:
        message.session_id = chat_service.create_session()
    
    # Verify session exists
    session = chat_service.get_session(message.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Process message through multi-agent system
    bot_response = await chat_service.process_message(
        message.session_id,
        message.message,
        message.selected_option
    )
    
    return bot_response

@router.get("/history/{session_id}", response_model=List[Dict])
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    session = chat_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return chat_service.get_chat_history(session_id)

@router.delete("/session/{session_id}")
async def delete_session(session_id: str):
    """Delete a chat session"""
    session = chat_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    del chat_service.sessions[session_id]
    return {"message": "Session deleted successfully"}

@router.post("/cleanup")
async def cleanup_sessions(hours: int = 24):
    """Cleanup old sessions"""
    chat_service.cleanup_old_sessions(hours)
    return {"message": f"Cleaned up sessions older than {hours} hours"}

@router.get("/system/status")
async def get_system_status():
    """Get multi-agent system status"""
    return chat_service.get_system_status()

@router.get("/system/health")
async def health_check():
    """Health check for the multi-agent system"""
    from ..services.multi_agent_service import multi_agent_service
    return await multi_agent_service.health_check()
