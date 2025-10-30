"""
RAG (Retrieval-Augmented Generation) system for Tamil PF Bot.
This system retrieves relevant information from the knowledge base and generates responses.
"""

import ollama
import logging
from pf_knowledge_base import get_knowledge_base

logger = logging.getLogger(__name__)

class RAGSystem:
    def __init__(self):
        """Initialize the RAG system with simple keyword matching."""
        self.ollama_model = "tinyllama"  # Lightweight model for local operation
        self.knowledge_base = get_knowledge_base()
        
        logger.info("RAG system initialized successfully")
    
    def retrieve_relevant_info(self, query, top_k=3):
        """Retrieve most relevant information from knowledge base using keyword matching."""
        try:
            query_lower = query.lower()
            relevant_info = []
            
            for item in self.knowledge_base:
                # Calculate relevance score based on keyword matches
                score = 0
                
                # Check topic match
                if any(word in item['topic'].lower() for word in query_lower.split()):
                    score += 3
                
                # Check Tamil content match
                if any(word in item['tamil'].lower() for word in query_lower.split()):
                    score += 2
                
                # Check English content match
                if any(word in item['english'].lower() for word in query_lower.split()):
                    score += 2
                
                # Check specific PF-related keywords
                pf_keywords = ['pf', 'வருமான வரி', 'withdraw', 'திரும்ப', 'transfer', 'மாற்று', 'online', 'ஆன்லைன்', 'document', 'ஆவணம்']
                for keyword in pf_keywords:
                    if keyword in query_lower and keyword in item['content'].lower():
                        score += 1
                
                if score > 0:
                    relevant_info.append({
                        'item': item,
                        'similarity': score / 10.0  # Normalize score
                    })
            
            # Sort by similarity score and return top-k
            relevant_info.sort(key=lambda x: x['similarity'], reverse=True)
            return relevant_info[:top_k]
            
        except Exception as e:
            logger.error(f"Error retrieving relevant info: {e}")
            return []
    
    def generate_response(self, query, conversation_history=None):
        """Generate a Tamil response using RAG."""
        try:
            # Retrieve relevant information
            relevant_info = self.retrieve_relevant_info(query)
            
            if not relevant_info:
                return "மன்னிக்கவும், உங்கள் கேள்விக்கு பதில் கிடைக்கவில்லை. மேலும் விவரங்களுடன் மீண்டும் கேளுங்கள்.", "Sorry, I couldn't find an answer to your question. Please ask with more details."
            
            # Prepare context for LLM
            context = self._prepare_context(relevant_info)
            
            # Create prompt for LLM
            prompt = self._create_prompt(query, context, conversation_history)
            
            # Generate response using Ollama with TinyLlama (lightweight model)
            # Optimized parameters for TinyLlama: temperature 0.7 for creativity, max_tokens 300 for concise responses
            response = ollama.chat(
                model=self.ollama_model,
                messages=[
                    {
                        'role': 'system',
                        'content': 'You are a helpful Tamil-speaking assistant for PF (Provident Fund) related queries. Provide accurate, helpful responses in Tamil based on the given context.'
                    },
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                options={
                    'temperature': 0.7,
                    'max_tokens': 300,
                }
            )
            
            tamil_response = response['message']['content'].strip()
            
            # Translate to English for UI
            english_translation = self._translate_to_english(tamil_response)
            
            return tamil_response, english_translation
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "மன்னிக்கவும், ஒரு பிழை ஏற்பட்டது. மீண்டும் முயற்சிக்கவும்.", "Sorry, an error occurred. Please try again."
    
    def _prepare_context(self, relevant_info):
        """Prepare context from relevant information."""
        context_parts = []
        
        for info in relevant_info:
            item = info['item']
            context_parts.append(f"Topic: {item['topic']}")
            context_parts.append(f"Tamil: {item['tamil']}")
            context_parts.append(f"Content: {item['content']}")
            context_parts.append("---")
        
        return "\n".join(context_parts)
    
    def _create_prompt(self, query, context, conversation_history=None):
        """Create prompt for LLM."""
        prompt_parts = [
            "Context about PF (Provident Fund) procedures:",
            context,
            "",
            f"User query: {query}",
            "",
            "Please provide a helpful response in Tamil based on the context above. Be concise and accurate."
        ]
        
        if conversation_history:
            prompt_parts.insert(0, f"Previous conversation:\n{conversation_history}\n")
        
        return "\n".join(prompt_parts)
    
    def _translate_to_english(self, tamil_text):
        """Translate Tamil text to English using simple mapping."""
        # Simple translation mapping for common responses
        translations = {
            "மன்னிக்கவும், உங்கள் கேள்விக்கு பதில் கிடைக்கவில்லை. மேலும் விவரங்களுடன் மீண்டும் கேளுங்கள்.": "Sorry, I couldn't find an answer to your question. Please ask again with more details.",
            "மன்னிக்கவும், ஒரு பிழை ஏற்பட்டது. மீண்டும் முயற்சிக்கவும்.": "Sorry, an error occurred. Please try again.",
            "வருமான வரி (PF) திரும்பப் பெறுதல்": "PF Withdrawal",
            "வருமான வரி (PF) மாற்றுதல்": "PF Transfer",
            "வருமான வரி (PF) ஆன்லைன் செயல்முறை": "PF Online Process",
            "வருமான வரி (PF) தேவையான ஆவணங்கள்": "PF Required Documents",
            "வருமான வரி (PF) பொதுவான பிரச்சினைகள்": "PF Common Issues",
            "வருமான வரி (PF) தொடர்பு தகவல்": "PF Contact Information"
        }
        
        # Check for exact match first
        if tamil_text in translations:
            return translations[tamil_text]
        
        # If no exact match, return a generic message
        return f"[Tamil response: {tamil_text}]"
    
    def extract_complaint_info(self, query, response):
        """Extract complaint information from user query and response."""
        complaint_info = {
            "name": None,
            "pf_number": None,
            "issue": None
        }
        
        # Simple keyword-based extraction
        query_lower = query.lower()
        
        # Extract name (look for common Tamil name patterns)
        if any(word in query_lower for word in ["பெயர்", "name", "நான்"]):
            # Try to extract name from context
            words = query.split()
            for i, word in enumerate(words):
                if word.lower() in ["பெயர்", "name", "நான்"] and i + 1 < len(words):
                    complaint_info["name"] = words[i + 1]
                    break
        
        # Extract PF number
        if any(word in query_lower for word in ["pf", "வருமான வரி", "எண்"]):
            # Look for number patterns
            import re
            numbers = re.findall(r'\d+', query)
            if numbers:
                complaint_info["pf_number"] = numbers[0]
        
        # Extract issue description
        if any(word in query_lower for word in ["பிரச்சினை", "problem", "புகார்", "complaint", "திரும்ப", "withdraw"]):
            complaint_info["issue"] = query
        
        return complaint_info
