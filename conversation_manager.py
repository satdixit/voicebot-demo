import json
import re
from typing import List, Dict, Optional
from datetime import datetime

class ConversationManager:
    def __init__(self, max_history=10):
        self.conversation_history = []
        self.max_history = max_history
        self.current_context = {}
        
        # Pleasantries and casual conversation patterns
        self.greeting_patterns = {
            'english': [
                r'\b(hi|hello|hey|good morning|good afternoon|good evening)\b',
                r'\b(how are you|how do you do|what\'s up)\b',
                r'\b(nice to meet you|pleasure to meet you)\b'
            ],
            'hindi': [
                r'\b(नमस्ते|नमस्कार|हैलो|हाय)\b',
                r'\b(आप कैसे हैं|कैसे हो|क्या हाल है)\b',
                r'\b(धन्यवाद|शुक्रिया|थैंक्स)\b'
            ]
        }
        
        self.thanks_patterns = {
            'english': [
                r'\b(thank you|thanks|thank you very much|appreciate it)\b',
                r'\b(that\'s helpful|that helps|perfect|great)\b'
            ],
            'hindi': [
                r'\b(धन्यवाद|शुक्रिया|बहुत धन्यवाद)\b',
                r'\b(यह मददगार है|बहुत अच्छा|शानदार)\b'
            ]
        }
        
        self.goodbye_patterns = {
            'english': [
                r'\b(goodbye|bye|see you|take care|have a good day)\b',
                r'\b(that\'s all|nothing else|no more questions)\b'
            ],
            'hindi': [
                r'\b(अलविदा|बाय|फिर मिलेंगे|सावधान रहना)\b',
                r'\b(बस इतना ही|और कुछ नहीं|कोई और सवाल नहीं)\b'
            ]
        }
        
        # Pleasantry responses
        self.pleasantry_responses = {
            'english': {
                'greeting': [
                    "Hello! I'm your AI assistant. How can I help you today?",
                    "Hi there! What would you like to know about?",
                    "Good to see you! What can I help you with?"
                ],
                'how_are_you': [
                    "I'm doing great, thank you for asking! How can I assist you today?",
                    "I'm here and ready to help! What would you like to learn about?",
                    "I'm doing well! What questions do you have for me?"
                ],
                'thanks': [
                    "You're very welcome! Is there anything else I can help you with?",
                    "Happy to help! Feel free to ask me anything else.",
                    "My pleasure! What else would you like to know?"
                ],
                'goodbye': [
                    "Goodbye! Feel free to come back anytime if you have more questions.",
                    "Take care! I'm here whenever you need help.",
                    "See you later! Have a great day!"
                ]
            },
            'hindi': {
                'greeting': [
                    "नमस्ते! मैं आपका AI सहायक हूं। आज मैं आपकी कैसे मदद कर सकता हूं?",
                    "हैलो! आप क्या जानना चाहेंगे?",
                    "आपसे मिलकर अच्छा लगा! मैं आपकी कैसे सहायता कर सकता हूं?"
                ],
                'how_are_you': [
                    "मैं बहुत अच्छा हूं, पूछने के लिए धन्यवाद! आज मैं आपकी कैसे सहायता कर सकता हूं?",
                    "मैं यहां हूं और मदद के लिए तैयार हूं! आप क्या सीखना चाहेंगे?",
                    "मैं ठीक हूं! आपके पास मेरे लिए क्या सवाल हैं?"
                ],
                'thanks': [
                    "आपका स्वागत है! क्या मैं आपकी और किसी चीज में मदद कर सकता हूं?",
                    "मदद करके खुशी हुई! बेझिझक कुछ और पूछिए।",
                    "मेरी खुशी है! आप और क्या जानना चाहेंगे?"
                ],
                'goodbye': [
                    "अलविदा! जब भी आपके पास और सवाल हों, आप वापस आ सकते हैं।",
                    "सावधान रहिए! जब भी आपको मदद चाहिए, मैं यहां हूं।",
                    "फिर मिलेंगे! आपका दिन शुभ हो!"
                ]
            }
        }
    
    def add_to_history(self, user_input: str, bot_response: str, confidence: float = 0.0, source: str = 'unknown'):
        """Add interaction to conversation history"""
        interaction = {
            'timestamp': datetime.now().isoformat(),
            'user_input': user_input,
            'bot_response': bot_response,
            'confidence': confidence,
            'source': source
        }
        
        self.conversation_history.append(interaction)
        
        # Keep only recent history
        if len(self.conversation_history) > self.max_history:
            self.conversation_history = self.conversation_history[-self.max_history:]
    
    def get_recent_context(self, num_interactions: int = 3) -> List[Dict]:
        """Get recent conversation context"""
        return self.conversation_history[-num_interactions:] if self.conversation_history else []
    
    def is_pleasantry(self, text: str, language: str) -> Optional[str]:
        """Check if the text is a pleasantry and return the type"""
        text_lower = text.lower().strip()
        
        # Check greetings
        for pattern in self.greeting_patterns.get(language, []):
            if re.search(pattern, text_lower, re.IGNORECASE):
                if 'how are you' in pattern or 'कैसे हैं' in pattern:
                    return 'how_are_you'
                return 'greeting'
        
        # Check thanks
        for pattern in self.thanks_patterns.get(language, []):
            if re.search(pattern, text_lower, re.IGNORECASE):
                return 'thanks'
        
        # Check goodbye
        for pattern in self.goodbye_patterns.get(language, []):
            if re.search(pattern, text_lower, re.IGNORECASE):
                return 'goodbye'
        
        return None
    
    def get_pleasantry_response(self, pleasantry_type: str, language: str) -> str:
        """Get appropriate response for pleasantry"""
        import random
        
        responses = self.pleasantry_responses.get(language, {}).get(pleasantry_type, [])
        if responses:
            return random.choice(responses)
        
        # Fallback
        if language == 'hindi':
            return "मैं आपकी मदद करने के लिए यहां हूं। क्या मैं आपके लिए कुछ कर सकता हूं?"
        else:
            return "I'm here to help you. Is there anything I can do for you?"
    
    def is_follow_up_question(self, text: str) -> bool:
        """Check if the current question is a follow-up to previous conversation"""
        follow_up_indicators = [
            'what about', 'how about', 'and what', 'also', 'additionally',
            'tell me more', 'explain more', 'can you elaborate',
            'what else', 'anything else', 'other', 'different',
            'क्या और', 'और क्या', 'अधिक बताएं', 'विस्तार से', 'और कुछ'
        ]
        
        text_lower = text.lower().strip()
        return any(indicator in text_lower for indicator in follow_up_indicators)
    
    def get_contextual_prompt(self, current_question: str, language: str, topic: str) -> str:
        """Generate contextual prompt based on conversation history"""
        recent_context = self.get_recent_context(2)
        
        if not recent_context:
            return ""
        
        context_text = ""
        for interaction in recent_context:
            context_text += f"User: {interaction['user_input']}\n"
            context_text += f"Assistant: {interaction['bot_response']}\n\n"
        
        if language == 'hindi':
            context_prompt = f"पिछली बातचीत का संदर्भ:\n{context_text}वर्तमान प्रश्न: {current_question}\n\nउपरोक्त संदर्भ को ध्यान में रखते हुए उत्तर दें।"
        else:
            context_prompt = f"Previous conversation context:\n{context_text}Current question: {current_question}\n\nPlease answer considering the above context."
        
        return context_prompt
    
    def build_full_context_prompt(self, current_question: str, conversation_history: List[Dict], language: str, topic: str) -> str:
        """Build full context prompt from entire conversation history"""
        if not conversation_history:
            return current_question
        
        # Build conversation context
        context_text = ""
        for interaction in conversation_history:
            context_text += f"User: {interaction['user_input']}\n"
            context_text += f"Assistant: {interaction['bot_response']}\n\n"
        
        # Add current question
        context_text += f"User: {current_question}\n"
        
        if language == 'hindi':
            context_prompt = f"""पूरी बातचीत का संदर्भ:
{context_text}
उपरोक्त पूरी बातचीत को ध्यान में रखते हुए वर्तमान प्रश्न का उत्तर दें। बातचीत के संदर्भ को बनाए रखें और प्राकृतिक रूप से जवाब दें।"""
        else:
            context_prompt = f"""Full conversation context:
{context_text}
Please answer the current question considering the entire conversation context above. Maintain conversational flow and respond naturally."""
        
        return context_prompt
    
    def should_use_confidence_threshold(self, confidence: float, threshold: float = 0.8) -> bool:
        """Check if confidence meets the threshold"""
        return confidence >= threshold
    
    def get_low_confidence_response(self, language: str) -> str:
        """Get response when confidence is below threshold"""
        if language == 'hindi':
            return "क्षमा करें, मेरे पास इस विषय के बारे में विशिष्ट जानकारी नहीं है। कृपया कोई अन्य प्रश्न पूछें या मुझे इस विषय के बारे में अधिक जानकारी देने के लिए कहें।"
        else:
            return "I'm sorry, I don't have specific information about that topic. Please ask me a different question or let me know if you'd like me to provide more information about a different aspect of this topic."
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        self.current_context = {}
