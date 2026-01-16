"""
Manager Agent for Multi-Agent System
Orchestrates requests and coordinates between specialized agents
"""

import json
import re
from typing import Dict, List, Any, Optional
from datetime import datetime

from .base_agent import BaseAgent
from .prompts import AgentType
from .tools import catalog_tool, inventory_tool, branch_tool

class ManagerAgent(BaseAgent):
    """Manager Agent that coordinates between specialized agents"""
    
    def __init__(self, model_name: str = "gemini-pro"):
        super().__init__(AgentType.MANAGER, model_name)
        self.specialized_agents = {}
    
    def register_agent(self, agent_type: AgentType, agent_instance) -> None:
        """Register a specialized agent"""
        self.specialized_agents[agent_type.value] = agent_instance
        self.logger.info(f"Registered agent: {agent_type.value}")
    
    async def _determine_routing(self, user_message: str) -> Dict[str, Any]:
        """Determine which agent(s) should handle the request"""
        try:
            routing_prompt = self.prompt_manager.get_routing_prompt(AgentType.MANAGER)
            routing_query = routing_prompt.format(query=user_message)
            
            # Use LLM to determine routing
            messages = [{"role": "user", "content": routing_query}]
            response = await self.llm.ainvoke([{"role": "user", "content": routing_query}])
            routing_response = response.content.lower()
            
            # Parse routing decision
            agents_to_use = []
            reasoning = routing_response
            
            # Simple keyword-based routing as fallback
            if "catalog" in routing_response or "product" in routing_response:
                agents_to_use.append("catalog_search")
            if "inventory" in routing_response or "stock" in routing_response or "availability" in routing_response:
                agents_to_use.append("inventory_search")
            if "branch" in routing_response or "location" in routing_response or "store" in routing_response:
                agents_to_use.append("branch_info")
            if "support" in routing_response or "help" in routing_response or "policy" in routing_response:
                agents_to_use.append("customer_support")
            
            # If no specific agents identified, default to customer support
            if not agents_to_use:
                agents_to_use.append("customer_support")
            
            return {
                "agents": agents_to_use,
                "reasoning": reasoning,
                "requires_coordination": len(agents_to_use) > 1
            }
            
        except Exception as e:
            self.logger.error(f"Error in routing determination: {e}")
            return {
                "agents": ["customer_support"],
                "reasoning": "Defaulting to customer support due to routing error",
                "requires_coordination": False
            }
    
    async def _coordinate_agents(self, user_message: str, session_id: str, 
                               routing_info: Dict[str, Any]) -> Dict[str, Any]:
        """Coordinate multiple agents to handle complex queries"""
        agent_responses = {}
        
        for agent_name in routing_info["agents"]:
            if agent_name in self.specialized_agents:
                try:
                    agent = self.specialized_agents[agent_name]
                    response = await agent.process_message(user_message, session_id)
                    agent_responses[agent_name] = response
                except Exception as e:
                    self.logger.error(f"Error from agent {agent_name}: {e}")
                    agent_responses[agent_name] = {
                        "error": str(e),
                        "agent": agent_name
                    }
        
        return agent_responses
    
    async def _synthesize_responses(self, user_message: str, agent_responses: Dict[str, Any], 
                                  routing_info: Dict[str, Any]) -> Dict[str, Any]:
        """Synthesize responses from multiple agents into a coherent answer"""
        if len(agent_responses) == 1:
            # Single agent response
            agent_name = list(agent_responses.keys())[0]
            return agent_responses[agent_name]["response"]
        
        # Multiple agent responses - synthesize
        try:
            synthesis_prompt = f"""
            User Query: {user_message}
            
            Agent Responses:
            """
            
            for agent_name, response in agent_responses.items():
                if "response" in response:
                    synthesis_prompt += f"\n{agent_name}: {response['response']}\n"
            
            synthesis_prompt += """
            
            Please synthesize these responses into a single, coherent, and helpful answer for the user.
            Maintain the same language as the user's query and ensure all relevant information is included.
            """
            
            messages = [{"role": "user", "content": synthesis_prompt}]
            response = await self.llm.ainvoke(messages)
            
            return {
                "text": response.content,
                "synthesized": True,
                "source_agents": list(agent_responses.keys()),
                "agent_responses": agent_responses
            }
            
        except Exception as e:
            self.logger.error(f"Error synthesizing responses: {e}")
            # Fallback: return the first successful response
            for response in agent_responses.values():
                if "response" in response and "error" not in response:
                    return response["response"]
            
            return {
                "text": "I apologize, but I encountered an error processing your request. Please try again.",
                "error": str(e)
            }
    
    async def _process_agent_response(self, user_message: str, agent_response: str, 
                                    session_id: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process manager agent response - orchestrate the entire flow"""
        try:
            # Determine routing
            routing_info = await self._determine_routing(user_message)
            
            # Coordinate agents
            agent_responses = await self._coordinate_agents(user_message, session_id, routing_info)
            
            # Synthesize responses
            final_response = await self._synthesize_responses(user_message, agent_responses, routing_info)
            
            # Add metadata
            final_response.update({
                "routing_info": routing_info,
                "coordination_metadata": {
                    "agents_used": list(agent_responses.keys()),
                    "requires_coordination": routing_info["requires_coordination"],
                    "timestamp": datetime.now().isoformat()
                }
            })
            
            return final_response
            
        except Exception as e:
            self.logger.error(f"Error in manager agent processing: {e}")
            return {
                "text": "I apologize, but I encountered an error processing your request. Please try again.",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def _get_capabilities(self) -> List[str]:
        """Get manager agent capabilities"""
        return [
            "Request routing and coordination",
            "Multi-agent orchestration",
            "Response synthesis",
            "Context management",
            "Language detection",
            "Conversation flow management"
        ]
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get status of the multi-agent system"""
        return {
            "manager_agent": {
                "status": "active",
                "model": self.model_name,
                "capabilities": self._get_capabilities()
            },
            "specialized_agents": {
                agent_name: {
                    "status": "active" if agent_name in self.specialized_agents else "inactive",
                    "type": agent_name
                }
                for agent_name in ["customer_support", "catalog_search", "inventory_search", "branch_info"]
            },
            "tools": {
                "catalog_search": "active",
                "inventory_search": "active",
                "branch_search": "active"
            },
            "timestamp": datetime.now().isoformat()
        }
    
    async def handle_direct_query(self, user_message: str, session_id: str) -> Dict[str, Any]:
        """Handle a direct query through the manager agent"""
        return await self.process_message(user_message, session_id)
