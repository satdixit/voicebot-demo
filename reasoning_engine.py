#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reasoning Engine Module for Tamil PF Bot
Handles LLM-based response generation using RAG system
"""

import ollama
import logging
import json
import re
from typing import Dict, List, Tuple, Optional
from rag_system import RAGSystem

logger = logging.getLogger(__name__)

class ReasoningEngine:
    def __init__(self, ollama_model="tinyllama"):
        """
        Initialize the reasoning engine.
        
        Args:
            ollama_model (str): Ollama model name to use (default: tinyllama for lightweight operation)
        """
        self.ollama_model = ollama_model
        self.rag_system = RAGSystem()
        self.conversation_state = {
            "name": None,
            "pf_number": None,
            "issue": None,
            "conversation_history": []
        }
        self._check_ollama_model()
    
    def _check_ollama_model(self):
        """Check if Ollama model is available and running."""
        try:
            # Try to list models to check if Ollama is running
            models_response = ollama.list()
            available_models = [model.model for model in models_response.models]
            
            if self.ollama_model not in available_models:
                logger.warning(f"Model {self.ollama_model} not found. Available models: {available_models}")
                logger.info(f"To install TinyLlama (lightweight model), run: ollama pull tinyllama")

                # Try to use tinyllama first, then fallback to other available models
                if "tinyllama" in available_models or "tinyllama:latest" in available_models:
                    self.ollama_model = "tinyllama" if "tinyllama" in available_models else "tinyllama:latest"
                    logger.info(f"Using TinyLlama model: {self.ollama_model}")
                elif available_models:
                    self.ollama_model = available_models[0]
                    logger.warning(f"TinyLlama not found. Using available model: {self.ollama_model}")
                    logger.info(f"Consider installing TinyLlama for better performance: ollama pull tinyllama")
                else:
                    logger.error("No Ollama models available. Please install a model first.")
                    logger.info("To install TinyLlama (recommended lightweight model), run: ollama pull tinyllama")
                    raise Exception("No Ollama models available")
            else:
                logger.info(f"Using Ollama model: {self.ollama_model} (Lightweight model for local operation)")
                
        except Exception as e:
            logger.error(f"Ollama connection failed: {e}")
            logger.info("Please ensure Ollama is installed and running. Visit: https://ollama.ai/")
            logger.info("To install TinyLlama (recommended lightweight model), run: ollama pull tinyllama")
            raise
    
    def generate_response(self, user_input: str, conversation_history: List[str] = None) -> Dict:
        """
        Generate Tamil response using RAG system.
        
        Args:
            user_input (str): User's input text
            conversation_history (List[str], optional): Previous conversation history
            
        Returns:
            Dict: Response with Tamil text, English translation, and metadata
        """
        try:
            if not user_input or not user_input.strip():
                return {
                    "success": False,
                    "tamil_response": "உங்கள் உள்ளீட்டை புரிந்துகொள்ள முடியவில்லை.",
                    "english_translation": "Could not understand your input.",
                    "error": "Empty input"
                }
            
            # Get conversation history for context
            if conversation_history is None:
                conversation_history = self.get_conversation_history()
            
            # Use RAG system to generate response
            tamil_response, english_translation = self.rag_system.generate_response(
                user_input, 
                conversation_history
            )
            
            # Update conversation history
            self.conversation_state["conversation_history"].append(f"பயனர்: {user_input}")
            self.conversation_state["conversation_history"].append(f"உதவியாளர்: {tamil_response}")
            
            # Extract complaint information
            complaint_info = self.rag_system.extract_complaint_info(user_input, tamil_response)
            self._update_complaint_info(complaint_info)
            
            logger.info(f"Generated response: {tamil_response}")
            
            return {
                "success": True,
                "tamil_response": tamil_response,
                "english_translation": english_translation,
                "complaint_info": complaint_info,
                "conversation_updated": True
            }
            
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            return {
                "success": False,
                "tamil_response": "மன்னிக்கவும், உங்கள் கோரிக்கையை புரிந்துகொள்ள முடியவில்லை. மீண்டும் முயற்சிக்கவும்.",
                "english_translation": "Sorry, I couldn't understand your request. Please try again.",
                "error": str(e)
            }
    
    def _update_complaint_info(self, complaint_info: Dict):
        """Update conversation state with extracted complaint information."""
        if complaint_info.get("name"):
            self.conversation_state["name"] = complaint_info["name"]
        if complaint_info.get("pf_number"):
            self.conversation_state["pf_number"] = complaint_info["pf_number"]
        if complaint_info.get("issue"):
            self.conversation_state["issue"] = complaint_info["issue"]
    
    def get_conversation_history(self) -> str:
        """Get formatted conversation history for display."""
        logger.info(f"Conversation state: {self.conversation_state}")
        
        if not self.conversation_state["conversation_history"]:
            return "No conversation yet. Start by speaking your complaint."
        
        history = []
        for i, message in enumerate(self.conversation_state["conversation_history"]):
            if i % 2 == 0:  # User messages
                history.append(f"👤 You: {message}")
            else:  # Bot messages
                history.append(f"🤖 Bot: {message}")
        
        return "\n".join(history)
    
    def get_conversation_state(self) -> Dict:
        """Get current conversation state."""
        return self.conversation_state.copy()
    
    def reset_conversation(self):
        """Reset the conversation state."""
        self.conversation_state = {
            "name": None,
            "pf_number": None,
            "issue": None,
            "conversation_history": []
        }
        logger.info("Conversation reset")
    
    def extract_complaint_info(self, user_input: str, llm_response: str) -> Dict:
        """
        Extract complaint information from user input and LLM response.
        
        Args:
            user_input (str): User's input text
            llm_response (str): LLM's response text
            
        Returns:
            Dict: Extracted complaint information
        """
        try:
            complaint_info = {
                "name": None,
                "pf_number": None,
                "issue": None
            }
            
            # Extract name (look for common Tamil name patterns)
            if not self.conversation_state["name"]:
                name_patterns = [
                    r"என் பெயர்\s+([^\s]+)",
                    r"நான்\s+([^\s]+)",
                    r"பெயர்\s+([^\s]+)",
                    r"name\s+is\s+([^\s]+)",
                    r"i\s+am\s+([^\s]+)"
                ]
                
                for pattern in name_patterns:
                    match = re.search(pattern, user_input, re.IGNORECASE)
                    if match:
                        complaint_info["name"] = match.group(1).strip()
                        break
            
            # Extract PF number
            if not self.conversation_state["pf_number"]:
                pf_patterns = [
                    r'பி\.எஃப்\s*எண்\s*:?\s*(\d{6,12})',
                    r'வருமான வரி எண்\s*:?\s*(\d{6,12})',
                    r'pf\s*number\s*:?\s*(\d{6,12})',
                    r'epf\s*number\s*:?\s*(\d{6,12})',
                    r'\b(\d{6,12})\b'  # Generic number pattern
                ]
                
                for pattern in pf_patterns:
                    match = re.search(pattern, user_input, re.IGNORECASE)
                    if match:
                        complaint_info["pf_number"] = match.group(1)
                        break
            
            # Extract issue description
            if not self.conversation_state["issue"]:
                issue_keywords = [
                    "பிரச்சினை", "புகார்", "கோரிக்கை", "சிக்கல்", "தொந்தரவு",
                    "problem", "complaint", "issue", "trouble", "concern"
                ]
                
                if any(keyword in user_input.lower() for keyword in issue_keywords):
                    # Extract the issue description
                    issue_text = user_input.strip()
                    complaint_info["issue"] = issue_text
            
            return complaint_info
            
        except Exception as e:
            logger.error(f"Failed to extract complaint info: {e}")
            return {"name": None, "pf_number": None, "issue": None}
    
    def is_complaint_complete(self) -> bool:
        """
        Check if enough information has been collected to save a complaint.
        
        Returns:
            bool: True if complaint is complete, False otherwise
        """
        return bool(
            self.conversation_state["name"] and 
            (self.conversation_state["pf_number"] or self.conversation_state["issue"])
        )
    
    def get_complaint_summary(self) -> Dict:
        """
        Get a summary of the current complaint information.
        
        Returns:
            Dict: Complaint summary
        """
        return {
            "name": self.conversation_state["name"],
            "pf_number": self.conversation_state["pf_number"],
            "issue": self.conversation_state["issue"],
            "is_complete": self.is_complaint_complete(),
            "conversation_length": len(self.conversation_state["conversation_history"])
        }
    
    def switch_model(self, new_model: str) -> bool:
        """
        Switch to a different Ollama model.
        
        Args:
            new_model (str): New model name
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Check if new model is available
            models_response = ollama.list()
            available_models = [model.model for model in models_response.models]
            
            if new_model not in available_models:
                logger.error(f"Model {new_model} not available. Available: {available_models}")
                return False
            
            self.ollama_model = new_model
            logger.info(f"Switched to model: {new_model}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to switch model: {e}")
            return False
