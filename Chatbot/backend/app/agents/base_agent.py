"""
Base Agent Class for Multi-Agent System
Provides common functionality for all specialized agents
"""

import os
import asyncio
from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
from datetime import datetime
import logging

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage, AIMessage
from dotenv import load_dotenv

from .prompts import PromptManager, AgentType

# Load environment variables
load_dotenv()

class BaseAgent(ABC):
    """Base class for all agents in the multi-agent system"""
    
    def __init__(self, agent_type: AgentType, model_name: str = "gemini-pro"):
        self.agent_type = agent_type
        self.model_name = model_name
        self.prompt_manager = PromptManager()
        self.logger = logging.getLogger(f"{__name__}.{agent_type.value}")
        
        # Initialize Gemini LLM
        self.llm = self._initialize_llm()
        
        # Conversation history
        self.conversation_history: Dict[str, List[Dict[str, Any]]] = {}
    
    def _initialize_llm(self) -> ChatGoogleGenerativeAI:
        """Initialize Google Gemini LLM"""
        try:
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise ValueError("GOOGLE_API_KEY environment variable is required")
            
            return ChatGoogleGenerativeAI(
                model=self.model_name,
                google_api_key=api_key,
                temperature=0.7,
                max_tokens=1024,
                timeout=30
            )
        except Exception as e:
            self.logger.error(f"Failed to initialize LLM: {e}")
            raise
    
    def _detect_language(self, text: str) -> str:
        """Detect language of input text"""
        return self.prompt_manager.detect_language(text)
    
    def _get_system_prompt(self, language: str = "en") -> str:
        """Get system prompt for this agent"""
        return self.prompt_manager.get_system_prompt(self.agent_type, language)
    
    def _build_messages(self, user_message: str, session_id: str, 
                       context: Optional[Dict[str, Any]] = None) -> List:
        """Build message chain for LLM"""
        language = self._detect_language(user_message)
        system_prompt = self._get_system_prompt(language)
        
        messages = [SystemMessage(content=system_prompt)]
        
        # Add conversation history
        if session_id in self.conversation_history:
            for msg in self.conversation_history[session_id][-10:]:  # Last 10 messages
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    messages.append(AIMessage(content=msg["content"]))
        
        # Add context if provided
        if context:
            context_str = f"Context: {context}"
            messages.append(HumanMessage(content=context_str))
        
        # Add current user message
        messages.append(HumanMessage(content=user_message))
        
        return messages
    
    def _update_conversation_history(self, session_id: str, user_message: str, 
                                   agent_response: str) -> None:
        """Update conversation history"""
        if session_id not in self.conversation_history:
            self.conversation_history[session_id] = []
        
        self.conversation_history[session_id].extend([
            {
                "role": "user",
                "content": user_message,
                "timestamp": datetime.now().isoformat()
            },
            {
                "role": "assistant",
                "content": agent_response,
                "timestamp": datetime.now().isoformat(),
                "agent": self.agent_type.value
            }
        ])
        
        # Keep only last 20 messages to manage memory
        if len(self.conversation_history[session_id]) > 20:
            self.conversation_history[session_id] = self.conversation_history[session_id][-20:]
    
    async def process_message(self, user_message: str, session_id: str, 
                            context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process user message and return response"""
        try:
            # Build messages for LLM
            messages = self._build_messages(user_message, session_id, context)
            
            # Get response from LLM
            response = await self.llm.ainvoke(messages)
            agent_response = response.content
            
            # Update conversation history
            self._update_conversation_history(session_id, user_message, agent_response)
            
            # Process agent-specific logic
            processed_response = await self._process_agent_response(
                user_message, agent_response, session_id, context
            )
            
            return {
                "agent": self.agent_type.value,
                "response": processed_response,
                "timestamp": datetime.now().isoformat(),
                "session_id": session_id
            }
            
        except Exception as e:
            self.logger.error(f"Error processing message: {e}")
            return {
                "agent": self.agent_type.value,
                "response": "I apologize, but I encountered an error processing your request. Please try again.",
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
                "session_id": session_id
            }
    
    @abstractmethod
    async def _process_agent_response(self, user_message: str, agent_response: str, 
                                    session_id: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process agent-specific response logic - to be implemented by subclasses"""
        pass
    
    def get_conversation_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Get conversation history for a session"""
        return self.conversation_history.get(session_id, [])
    
    def clear_conversation_history(self, session_id: str) -> None:
        """Clear conversation history for a session"""
        if session_id in self.conversation_history:
            del self.conversation_history[session_id]
    
    def get_agent_info(self) -> Dict[str, Any]:
        """Get agent information"""
        return {
            "agent_type": self.agent_type.value,
            "model_name": self.model_name,
            "capabilities": self._get_capabilities(),
            "supported_languages": ["en", "he"]
        }
    
    @abstractmethod
    def _get_capabilities(self) -> List[str]:
        """Get list of agent capabilities - to be implemented by subclasses"""
        pass
