"""
Specialized Agents for Multi-Agent System
Implements Customer Support, Catalog Search, Inventory Search, and Branch Information agents
"""

import json
from typing import Dict, List, Any, Optional
from datetime import datetime

from .base_agent import BaseAgent
from .prompts import AgentType
from .tools import catalog_tool, inventory_tool, branch_tool

class CustomerSupportAgent(BaseAgent):
    """Agent specialized in customer support and general inquiries"""
    
    def __init__(self, model_name: str = "gemini-pro"):
        super().__init__(AgentType.CUSTOMER_SUPPORT, model_name)
        
        # Common support topics and responses
        self.support_topics = {
            "return_policy": {
                "en": "Our return policy allows returns within 30 days of purchase with original receipt. Items must be in original condition.",
                "he": "מדיניות ההחזרה שלנו מאפשרת החזרות תוך 30 יום מהרכישה עם קבלה מקורית. הפריטים חייבים להיות במצב מקורי."
            },
            "warranty": {
                "en": "We offer a 1-year warranty on all electronic products and 6 months on accessories.",
                "he": "אנו מציעים אחריות של שנה על כל המוצרים האלקטרוניים ו-6 חודשים על אביזרים."
            },
            "shipping": {
                "en": "Standard shipping takes 3-5 business days. Express shipping is available for next-day delivery.",
                "he": "משלוח רגיל לוקח 3-5 ימי עסקים. משלוח מהיר זמין למשלוח למחרת."
            },
            "payment": {
                "en": "We accept all major credit cards, PayPal, and bank transfers.",
                "he": "אנו מקבלים את כל כרטיסי האשראי הגדולים, PayPal והעברות בנקאיות."
            }
        }
    
    async def _process_agent_response(self, user_message: str, agent_response: str, 
                                    session_id: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process customer support specific logic"""
        try:
            language = self._detect_language(user_message)
            
            # Check if query matches common support topics
            enhanced_response = agent_response
            additional_info = []
            
            user_lower = user_message.lower()
            
            # Add relevant support information
            if any(word in user_lower for word in ["return", "refund", "החזרה"]):
                topic_info = self.support_topics["return_policy"][language]
                additional_info.append(f"Return Policy: {topic_info}")
            
            if any(word in user_lower for word in ["warranty", "guarantee", "אחריות"]):
                topic_info = self.support_topics["warranty"][language]
                additional_info.append(f"Warranty Information: {topic_info}")
            
            if any(word in user_lower for word in ["shipping", "delivery", "משלוח"]):
                topic_info = self.support_topics["shipping"][language]
                additional_info.append(f"Shipping Information: {topic_info}")
            
            if any(word in user_lower for word in ["payment", "pay", "תשלום"]):
                topic_info = self.support_topics["payment"][language]
                additional_info.append(f"Payment Options: {topic_info}")
            
            # Combine response with additional information
            if additional_info:
                enhanced_response += "\n\n" + "\n\n".join(additional_info)
            
            return {
                "text": enhanced_response,
                "message_type": "text",
                "support_topics_covered": [topic for topic in self.support_topics.keys() 
                                         if any(keyword in user_lower for keyword in self._get_topic_keywords(topic))],
                "language": language,
                "escalation_available": self._should_escalate(user_message),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error in customer support processing: {e}")
            return {
                "text": agent_response,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def _get_topic_keywords(self, topic: str) -> List[str]:
        """Get keywords for each support topic"""
        keywords = {
            "return_policy": ["return", "refund", "החזרה", "החזר"],
            "warranty": ["warranty", "guarantee", "אחריות"],
            "shipping": ["shipping", "delivery", "משלוח"],
            "payment": ["payment", "pay", "תשלום"]
        }
        return keywords.get(topic, [])
    
    def _should_escalate(self, user_message: str) -> bool:
        """Determine if query should be escalated to human support"""
        escalation_keywords = ["complaint", "angry", "frustrated", "manager", "supervisor", "תלונה", "כועס", "מנהל"]
        return any(keyword in user_message.lower() for keyword in escalation_keywords)
    
    def _get_capabilities(self) -> List[str]:
        """Get customer support agent capabilities"""
        return [
            "General customer inquiries",
            "Policy information",
            "FAQ responses",
            "Complaint handling",
            "Account assistance",
            "Escalation management",
            "Multi-language support"
        ]

class CatalogSearchAgent(BaseAgent):
    """Agent specialized in product catalog search and recommendations"""
    
    def __init__(self, model_name: str = "gemini-pro"):
        super().__init__(AgentType.CATALOG_SEARCH, model_name)
    
    async def _process_agent_response(self, user_message: str, agent_response: str, 
                                    session_id: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process catalog search specific logic"""
        try:
            language = self._detect_language(user_message)
            
            # Extract search terms and perform catalog search
            search_results = await self._perform_catalog_search(user_message)
            
            # Enhance response with product information
            if search_results:
                enhanced_response = agent_response + "\n\nHere are some relevant products:\n"
                
                products = []
                for result in search_results[:3]:  # Top 3 results
                    product_info = f"• **{result['name']}** - ${result['price']}\n"
                    product_info += f"  {result['description']}\n"
                    if result.get('image_url'):
                        product_info += f"  [View Product]({result['image_url']})\n"
                    enhanced_response += product_info + "\n"
                    
                    products.append({
                        "id": result['id'],
                        "name": result['name'],
                        "price": result['price'],
                        "description": result['description'],
                        "image_url": result.get('image_url'),
                        "category": result.get('category'),
                        "brand": result.get('brand')
                    })
                
                return {
                    "text": enhanced_response,
                    "message_type": "products",
                    "products": products,
                    "search_results_count": len(search_results),
                    "language": language,
                    "images": [p.get('image_url') for p in products if p.get('image_url')],
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "text": agent_response + "\n\nI couldn't find any products matching your search. Please try different keywords or browse our categories.",
                    "message_type": "text",
                    "search_results_count": 0,
                    "language": language,
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Error in catalog search processing: {e}")
            return {
                "text": agent_response,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _perform_catalog_search(self, query: str) -> List[Dict[str, Any]]:
        """Perform catalog search using the catalog tool"""
        try:
            # Extract category if mentioned
            category = None
            categories = ["electronics", "audio", "computers", "phones", "tablets"]
            for cat in categories:
                if cat in query.lower():
                    category = cat
                    break
            
            # Perform search
            results = await catalog_tool.search_products(query, category=category, max_results=5)
            return results
            
        except Exception as e:
            self.logger.error(f"Error performing catalog search: {e}")
            return []
    
    def _get_capabilities(self) -> List[str]:
        """Get catalog search agent capabilities"""
        return [
            "Product search and discovery",
            "Product recommendations",
            "Category browsing",
            "Price comparisons",
            "Product specifications",
            "Image-based product display",
            "Multi-language product information"
        ]

class InventorySearchAgent(BaseAgent):
    """Agent specialized in inventory and stock management"""
    
    def __init__(self, model_name: str = "gemini-pro"):
        super().__init__(AgentType.INVENTORY_SEARCH, model_name)
    
    async def _process_agent_response(self, user_message: str, agent_response: str, 
                                    session_id: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process inventory search specific logic"""
        try:
            language = self._detect_language(user_message)
            
            # Extract product information from query
            inventory_info = await self._check_inventory(user_message)
            
            if inventory_info:
                enhanced_response = agent_response + "\n\nInventory Information:\n"
                
                for product_id, info in inventory_info.items():
                    if info.get("available"):
                        enhanced_response += f"✅ **Available** - {info['total_available_stock']} units in stock\n"
                        enhanced_response += f"📦 Estimated delivery: {info['estimated_delivery']}\n"
                        
                        # Add location details
                        for location in info.get('locations', []):
                            enhanced_response += f"   • {location['warehouse']}: {location['available_stock']} units\n"
                    else:
                        enhanced_response += f"❌ **Out of Stock**\n"
                        if info.get('locations'):
                            for location in info['locations']:
                                if location.get('restock_date'):
                                    enhanced_response += f"   • Expected restock: {location['restock_date']}\n"
                    
                    enhanced_response += "\n"
                
                return {
                    "text": enhanced_response,
                    "message_type": "inventory",
                    "inventory_data": inventory_info,
                    "language": language,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "text": agent_response + "\n\nPlease specify which product you'd like to check inventory for.",
                    "message_type": "text",
                    "language": language,
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Error in inventory search processing: {e}")
            return {
                "text": agent_response,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _check_inventory(self, query: str) -> Dict[str, Any]:
        """Check inventory for products mentioned in query"""
        try:
            # First, search for products to get product IDs
            search_results = await catalog_tool.search_products(query, max_results=3)
            
            inventory_info = {}
            for result in search_results:
                product_id = result['id']
                availability = await inventory_tool.check_availability(product_id)
                inventory_info[product_id] = availability
            
            return inventory_info
            
        except Exception as e:
            self.logger.error(f"Error checking inventory: {e}")
            return {}
    
    def _get_capabilities(self) -> List[str]:
        """Get inventory search agent capabilities"""
        return [
            "Real-time stock checking",
            "Availability verification",
            "Delivery estimates",
            "Warehouse location info",
            "Restock notifications",
            "Multi-location inventory",
            "Stock level reporting"
        ]

class BranchInformationAgent(BaseAgent):
    """Agent specialized in branch and location information"""
    
    def __init__(self, model_name: str = "gemini-pro"):
        super().__init__(AgentType.BRANCH_INFO, model_name)
    
    async def _process_agent_response(self, user_message: str, agent_response: str, 
                                    session_id: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process branch information specific logic"""
        try:
            language = self._detect_language(user_message)
            
            # Extract location/service information from query
            branch_info = await self._find_branches(user_message)
            
            if branch_info:
                enhanced_response = agent_response + "\n\nBranch Information:\n"
                
                for branch in branch_info:
                    enhanced_response += f"🏢 **{branch['name']}**\n"
                    enhanced_response += f"📍 {branch['address']}, {branch['city']}\n"
                    enhanced_response += f"📞 {branch['phone']}\n"
                    enhanced_response += f"✉️ {branch['email']}\n"
                    
                    # Add hours
                    enhanced_response += "🕒 Hours:\n"
                    for day, hours in branch['hours'].items():
                        enhanced_response += f"   • {day.capitalize()}: {hours}\n"
                    
                    # Add services
                    enhanced_response += f"🛠️ Services: {', '.join(branch['services'])}\n"
                    
                    # Add current status if available
                    if 'current_status' in branch:
                        status_emoji = "🟢" if "Open" in branch['current_status'] else "🔴"
                        enhanced_response += f"{status_emoji} Status: {branch['current_status']}\n"
                    
                    enhanced_response += "\n"
                
                return {
                    "text": enhanced_response,
                    "message_type": "branches",
                    "branches": branch_info,
                    "language": language,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "text": agent_response + "\n\nPlease specify which city or service you're looking for.",
                    "message_type": "text",
                    "language": language,
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Error in branch information processing: {e}")
            return {
                "text": agent_response,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _find_branches(self, query: str) -> List[Dict[str, Any]]:
        """Find branches based on query"""
        try:
            # Extract city and service from query
            cities = ["tel aviv", "haifa", "beer sheva", "תל אביב", "חיפה", "באר שבע"]
            services = ["sales", "support", "technical", "returns", "מכירות", "תמיכה", "טכני"]
            
            city = None
            service = None
            
            query_lower = query.lower()
            for c in cities:
                if c in query_lower:
                    city = c
                    break
            
            for s in services:
                if s in query_lower:
                    service = s
                    break
            
            # Search branches
            branches = await branch_tool.find_branches(city=city, service=service)
            
            # Add current status for each branch
            for branch in branches:
                branch_details = await branch_tool.get_branch_details(branch['id'])
                if branch_details and 'current_status' in branch_details:
                    branch['current_status'] = branch_details['current_status']
            
            return branches
            
        except Exception as e:
            self.logger.error(f"Error finding branches: {e}")
            return []
    
    def _get_capabilities(self) -> List[str]:
        """Get branch information agent capabilities"""
        return [
            "Branch location search",
            "Operating hours information",
            "Contact details",
            "Service availability",
            "Real-time status",
            "Directions assistance",
            "Multi-language support"
        ]
