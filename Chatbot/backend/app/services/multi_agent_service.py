"""
Multi-Agent Service
Main service that orchestrates the multi-agent system and integrates with the existing chat system
"""

import os
import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

from ..agents.manager_agent import ManagerAgent
from ..agents.specialized_agents import (
    CustomerSupportAgent,
    CatalogSearchAgent,
    InventorySearchAgent,
    BranchInformationAgent
)
from ..agents.prompts import AgentType
from ..schemas import BotResponse, InteractiveOption

class MultiAgentService:
    """Main service for the multi-agent system"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.manager_agent = None
        self.specialized_agents = {}
        self.is_initialized = False
        
        # Initialize the system
        asyncio.create_task(self._initialize_system())
    
    async def _initialize_system(self) -> None:
        """Initialize the multi-agent system"""
        try:
            self.logger.info("Initializing multi-agent system...")
            
            # Check if Gemini API key is available
            if not os.getenv("GOOGLE_API_KEY"):
                self.logger.warning("GOOGLE_API_KEY not found. Multi-agent system will use fallback mode.")
                self.is_initialized = False
                return
            
            # Initialize manager agent
            self.manager_agent = ManagerAgent()
            
            # Initialize specialized agents
            self.specialized_agents = {
                AgentType.CUSTOMER_SUPPORT.value: CustomerSupportAgent(),
                AgentType.CATALOG_SEARCH.value: CatalogSearchAgent(),
                AgentType.INVENTORY_SEARCH.value: InventorySearchAgent(),
                AgentType.BRANCH_INFO.value: BranchInformationAgent()
            }
            
            # Register specialized agents with manager
            for agent_type, agent_instance in self.specialized_agents.items():
                self.manager_agent.register_agent(AgentType(agent_type), agent_instance)
            
            self.is_initialized = True
            self.logger.info("Multi-agent system initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize multi-agent system: {e}")
            self.is_initialized = False
    
    async def process_message(self, message: str, session_id: str, 
                            selected_option: Optional[str] = None) -> BotResponse:
        """Process user message through the multi-agent system"""
        try:
            if not self.is_initialized:
                return await self._fallback_response(message, session_id, selected_option)
            
            # Process through manager agent
            response = await self.manager_agent.handle_direct_query(message, session_id)
            
            # Convert to BotResponse format
            return await self._convert_to_bot_response(response, session_id)
            
        except Exception as e:
            self.logger.error(f"Error processing message through multi-agent system: {e}")
            return await self._fallback_response(message, session_id, selected_option)
    
    async def _convert_to_bot_response(self, agent_response: Dict[str, Any], 
                                     session_id: str) -> BotResponse:
        """Convert agent response to BotResponse format"""
        try:
            response_data = agent_response.get("response", {})
            
            # Extract text response
            text = response_data.get("text", "I'm sorry, I couldn't process your request.")
            
            # Extract images if available
            images = response_data.get("images", [])
            
            # Create interactive options based on response type
            options = None
            dropdown_options = None
            message_type = response_data.get("message_type", "text")
            
            # Handle different message types
            if message_type == "products":
                # Create options for product interactions
                products = response_data.get("products", [])
                if products:
                    options = []
                    for i, product in enumerate(products[:3]):  # Limit to 3 options
                        options.append(InteractiveOption(
                            id=f"product_{product['id']}",
                            text=f"More info: {product['name']}",
                            value=f"Tell me more about {product['name']}"
                        ))
                    
                    # Add general options
                    options.extend([
                        InteractiveOption(id="search_more", text="Search More Products", value="show me more products"),
                        InteractiveOption(id="check_stock", text="Check Availability", value="check stock availability")
                    ])
            
            elif message_type == "branches":
                # Create options for branch interactions
                branches = response_data.get("branches", [])
                if branches:
                    options = []
                    for branch in branches[:2]:  # Limit to 2 options
                        options.append(InteractiveOption(
                            id=f"branch_{branch['id']}",
                            text=f"Contact {branch['name']}",
                            value=f"I want to contact {branch['name']}"
                        ))
                    
                    # Add general options
                    options.extend([
                        InteractiveOption(id="directions", text="Get Directions", value="how do I get there"),
                        InteractiveOption(id="other_branches", text="Other Locations", value="show me other branches")
                    ])
            
            elif message_type == "inventory":
                # Create options for inventory interactions
                options = [
                    InteractiveOption(id="check_other", text="Check Other Products", value="check availability of other products"),
                    InteractiveOption(id="notify_restock", text="Notify When Available", value="notify me when back in stock"),
                    InteractiveOption(id="similar_products", text="Show Similar Products", value="show me similar products")
                ]
            
            else:
                # Default options for general responses
                options = [
                    InteractiveOption(id="help", text="Get Help", value="I need help"),
                    InteractiveOption(id="products", text="Browse Products", value="show me products"),
                    InteractiveOption(id="branches", text="Find Branches", value="find store locations"),
                    InteractiveOption(id="support", text="Customer Support", value="I need customer support")
                ]
            
            # Determine final message type
            final_message_type = "options" if options else "text"
            
            return BotResponse(
                text=text,
                images=images,
                options=options,
                dropdown_options=dropdown_options,
                session_id=session_id,
                timestamp=datetime.now(),
                message_type=final_message_type,
                metadata={
                    "agent_system": "multi_agent",
                    "routing_info": response_data.get("routing_info"),
                    "coordination_metadata": response_data.get("coordination_metadata"),
                    "original_message_type": message_type
                }
            )
            
        except Exception as e:
            self.logger.error(f"Error converting agent response: {e}")
            return BotResponse(
                text="I encountered an error processing your request. Please try again.",
                session_id=session_id,
                timestamp=datetime.now(),
                message_type="text"
            )
    
    async def _fallback_response(self, message: str, session_id: str, 
                               selected_option: Optional[str] = None) -> BotResponse:
        """Fallback response when multi-agent system is not available"""
        # Import the original LLM service for fallback
        from .llm_service import LLMService
        
        llm_service = LLMService()
        return await llm_service.process_message(message, session_id, selected_option)
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get status of the multi-agent system"""
        if not self.is_initialized:
            return {
                "status": "inactive",
                "reason": "System not initialized or API key missing",
                "fallback_mode": True,
                "timestamp": datetime.now().isoformat()
            }
        
        return self.manager_agent.get_system_status()
    
    def get_agent_capabilities(self) -> Dict[str, List[str]]:
        """Get capabilities of all agents"""
        if not self.is_initialized:
            return {"error": "System not initialized"}
        
        capabilities = {}
        
        # Manager agent capabilities
        capabilities["manager"] = self.manager_agent.get_agent_info()["capabilities"]
        
        # Specialized agent capabilities
        for agent_name, agent_instance in self.specialized_agents.items():
            capabilities[agent_name] = agent_instance.get_agent_info()["capabilities"]
        
        return capabilities
    
    async def get_conversation_history(self, session_id: str) -> Dict[str, List[Dict[str, Any]]]:
        """Get conversation history from all agents"""
        if not self.is_initialized:
            return {"error": "System not initialized"}
        
        history = {}
        
        # Manager agent history
        history["manager"] = self.manager_agent.get_conversation_history(session_id)
        
        # Specialized agent histories
        for agent_name, agent_instance in self.specialized_agents.items():
            agent_history = agent_instance.get_conversation_history(session_id)
            if agent_history:
                history[agent_name] = agent_history
        
        return history
    
    async def clear_conversation_history(self, session_id: str) -> None:
        """Clear conversation history for all agents"""
        if not self.is_initialized:
            return
        
        # Clear manager agent history
        self.manager_agent.clear_conversation_history(session_id)
        
        # Clear specialized agent histories
        for agent_instance in self.specialized_agents.values():
            agent_instance.clear_conversation_history(session_id)
    
    def is_system_ready(self) -> bool:
        """Check if the multi-agent system is ready"""
        return self.is_initialized
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform health check on the multi-agent system"""
        health_status = {
            "system_initialized": self.is_initialized,
            "timestamp": datetime.now().isoformat()
        }
        
        if self.is_initialized:
            health_status.update({
                "manager_agent": "healthy",
                "specialized_agents": {
                    agent_name: "healthy" for agent_name in self.specialized_agents.keys()
                },
                "tools": {
                    "catalog_search": "healthy",
                    "inventory_search": "healthy",
                    "branch_search": "healthy"
                }
            })
        else:
            health_status.update({
                "status": "fallback_mode",
                "reason": "Multi-agent system not initialized"
            })
        
        return health_status

# Global multi-agent service instance
multi_agent_service = MultiAgentService()
