import uuid
from datetime import datetime
from typing import Dict, List, Optional
from ..schemas import BotResponse, InteractiveOption

class LLMService:
    """Demo LLM service with predefined responses and interactive elements"""
    
    def __init__(self):
        self.demo_responses = self._init_demo_responses()
        self.conversation_state = {}
    
    def _init_demo_responses(self) -> Dict:
        """Initialize demo responses with RTL and interactive examples"""
        return {
            "greeting": {
                "en": "Hello! I'm your assistant. How can I help you today?",
                "he": "שלום! אני העוזר שלך. איך אני יכול לעזור לך היום?",
                "options": [
                    InteractiveOption(id="help", text="Get Help", value="help"),
                    InteractiveOption(id="services", text="Our Services", value="services"),
                    InteractiveOption(id="contact", text="Contact Us", value="contact")
                ]
            },
            "help": {
                "en": "I can assist you with various tasks. What would you like to know?",
                "he": "אני יכול לעזור לך במשימות שונות. מה תרצה לדעת?",
                "dropdown_options": [
                    InteractiveOption(id="faq", text="FAQ", value="faq"),
                    InteractiveOption(id="tutorials", text="Tutorials", value="tutorials"),
                    InteractiveOption(id="support", text="Technical Support", value="support")
                ]
            },
            "services": {
                "en": "We offer comprehensive web development services including chatbot integration.",
                "he": "אנחנו מציעים שירותי פיתוח אתרים מקיפים כולל שילוב צ'אטבוט.",
                "images": ["https://via.placeholder.com/300x200/4F46E5/FFFFFF?text=Web+Development"]
            },
            "contact": {
                "en": "You can reach us through multiple channels:",
                "he": "אתה יכול להגיע אלינו דרך מספר ערוצים:",
                "options": [
                    InteractiveOption(id="email", text="Email Support", value="email"),
                    InteractiveOption(id="phone", text="Phone Call", value="phone"),
                    InteractiveOption(id="chat", text="Live Chat", value="chat")
                ]
            },
            "faq": {
                "en": "Here are our most frequently asked questions:",
                "he": "הנה השאלות הנפוצות ביותר שלנו:",
                "dropdown_options": [
                    InteractiveOption(id="pricing", text="Pricing Information", value="pricing"),
                    InteractiveOption(id="features", text="Feature Details", value="features"),
                    InteractiveOption(id="integration", text="Integration Guide", value="integration")
                ]
            }
        }
    
    def _detect_language(self, text: str) -> str:
        """Simple language detection based on Hebrew characters"""
        hebrew_chars = sum(1 for char in text if '\u0590' <= char <= '\u05FF')
        return "he" if hebrew_chars > len(text) * 0.3 else "en"
    
    def _get_response_by_key(self, key: str, language: str = "en") -> Dict:
        """Get response by key with language support"""
        if key in self.demo_responses:
            response_data = self.demo_responses[key]
            return {
                "text": response_data.get(language, response_data.get("en", "")),
                "images": response_data.get("images"),
                "options": response_data.get("options"),
                "dropdown_options": response_data.get("dropdown_options")
            }
        return {"text": "I'm not sure how to help with that. Can you try rephrasing?"}
    
    async def process_message(self, message: str, session_id: str, 
                            selected_option: Optional[str] = None) -> BotResponse:
        """Process user message and return bot response"""
        
        # Detect language
        language = self._detect_language(message)
        
        # Handle selected options
        if selected_option:
            response_data = self._get_response_by_key(selected_option, language)
        else:
            # Simple keyword matching for demo
            message_lower = message.lower()
            if any(word in message_lower for word in ["hello", "hi", "שלום", "היי"]):
                response_data = self._get_response_by_key("greeting", language)
            elif any(word in message_lower for word in ["help", "עזרה"]):
                response_data = self._get_response_by_key("help", language)
            elif any(word in message_lower for word in ["service", "שירות"]):
                response_data = self._get_response_by_key("services", language)
            elif any(word in message_lower for word in ["contact", "צור קשר"]):
                response_data = self._get_response_by_key("contact", language)
            else:
                # Default response with options
                response_data = self._get_response_by_key("greeting", language)
        
        # Determine message type
        message_type = "text"
        if response_data.get("options"):
            message_type = "options"
        elif response_data.get("dropdown_options"):
            message_type = "dropdown"
        
        return BotResponse(
            text=response_data["text"],
            images=response_data.get("images"),
            options=response_data.get("options"),
            dropdown_options=response_data.get("dropdown_options"),
            session_id=session_id,
            timestamp=datetime.now(),
            message_type=message_type
        )
