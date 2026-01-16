import uuid
from datetime import datetime
from typing import Dict, List, Optional
from ..schemas import ChatSession, BotResponse
from .multi_agent_service import multi_agent_service

class ChatService:
    """Service for managing chat sessions and history"""
    
    def __init__(self):
        self.sessions: Dict[str, ChatSession] = {}
    
    def create_session(self) -> str:
        """Create a new chat session"""
        session_id = str(uuid.uuid4())
        session = ChatSession(
            session_id=session_id,
            messages=[],
            created_at=datetime.now(),
            last_activity=datetime.now()
        )
        self.sessions[session_id] = session
        return session_id
    
    def get_session(self, session_id: str) -> Optional[ChatSession]:
        """Get session by ID"""
        return self.sessions.get(session_id)
    
    def add_user_message(self, session_id: str, message: str, 
                        selected_option: Optional[str] = None) -> bool:
        """Add user message to session"""
        session = self.get_session(session_id)
        if not session:
            return False
        
        message_data = {
            "type": "user",
            "content": message,
            "selected_option": selected_option,
            "timestamp": datetime.now().isoformat()
        }
        session.messages.append(message_data)
        session.last_activity = datetime.now()
        return True
    
    def add_bot_response(self, session_id: str, response: BotResponse) -> bool:
        """Add bot response to session"""
        session = self.get_session(session_id)
        if not session:
            return False
        
        message_data = {
            "type": "bot",
            "content": response.text,
            "images": response.images,
            "options": [opt.dict() for opt in response.options] if response.options else None,
            "dropdown_options": [opt.dict() for opt in response.dropdown_options] if response.dropdown_options else None,
            "message_type": response.message_type,
            "timestamp": response.timestamp.isoformat()
        }
        session.messages.append(message_data)
        session.last_activity = datetime.now()
        return True
    
    def get_chat_history(self, session_id: str) -> List[Dict]:
        """Get chat history for session"""
        session = self.get_session(session_id)
        return session.messages if session else []
    
    async def process_message(self, session_id: str, message: str, 
                            selected_option: Optional[str] = None) -> BotResponse:
        """Process user message through the multi-agent system"""
        # Add user message to session
        self.add_user_message(session_id, message, selected_option)
        
        # Process through multi-agent system
        response = await multi_agent_service.process_message(message, session_id, selected_option)
        
        # Add bot response to session
        self.add_bot_response(session_id, response)
        
        return response
    
    def get_system_status(self) -> Dict:
        """Get multi-agent system status"""
        return multi_agent_service.get_system_status()
    
    def cleanup_old_sessions(self, hours: int = 24):
        """Remove sessions older than specified hours"""
        cutoff_time = datetime.now().timestamp() - (hours * 3600)
        sessions_to_remove = []
        
        for session_id, session in self.sessions.items():
            if session.last_activity.timestamp() < cutoff_time:
                sessions_to_remove.append(session_id)
        
        for session_id in sessions_to_remove:
            del self.sessions[session_id]
