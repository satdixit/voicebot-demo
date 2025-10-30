#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bot Orchestrator Module for Tamil PF Bot
Coordinates all components: Speech-to-Text, Reasoning, and Text-to-Speech
"""

import json
import os
import datetime
import logging
from typing import Dict, Optional, Tuple
from speech_to_text import SpeechToTextProcessor
from reasoning_engine import ReasoningEngine
from text_to_speech import TextToSpeechProcessor

logger = logging.getLogger(__name__)

class TamilPFBotOrchestrator:
    def __init__(self, complaints_file="complaints.json"):
        """
        Initialize the Tamil PF Bot orchestrator.
        
        Args:
            complaints_file (str): Path to complaints JSON file
        """
        self.complaints_file = complaints_file
        
        # Initialize all components
        self.speech_to_text = SpeechToTextProcessor()
        self.reasoning_engine = ReasoningEngine()
        self.text_to_speech = TextToSpeechProcessor()
        
        # Setup complaints file
        self._setup_complaints_file()
        
        logger.info("Tamil PF Bot Orchestrator initialized successfully")
    
    def _setup_complaints_file(self):
        """Create complaints.json file if it doesn't exist."""
        if not os.path.exists(self.complaints_file):
            with open(self.complaints_file, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)
            logger.info(f"Created {self.complaints_file}")
    
    def process_voice_input(self, audio_file_path: str) -> Dict:
        """
        Main processing function for voice input.
        
        Args:
            audio_file_path (str): Path to audio file
            
        Returns:
            Dict: Complete processing result with all outputs
        """
        try:
            logger.info(f"Processing voice input: {audio_file_path}")
            
            # Step 1: Speech-to-Text
            stt_result = self.speech_to_text.transcribe_audio(audio_file_path)
            
            if not stt_result["success"]:
                return {
                    "success": False,
                    "stage": "speech_to_text",
                    "tamil_response": stt_result["text"],
                    "english_translation": "Audio transcription failed",
                    "audio_response": None,
                    "conversation_history": self.reasoning_engine.get_conversation_history(),
                    "error": stt_result.get("error", "Unknown STT error")
                }
            
            transcribed_text = stt_result["text"]
            logger.info(f"Transcribed text: {transcribed_text}")
            
            # Step 2: Reasoning (LLM Response Generation)
            reasoning_result = self.reasoning_engine.generate_response(transcribed_text)
            
            if not reasoning_result["success"]:
                return {
                    "success": False,
                    "stage": "reasoning",
                    "tamil_response": reasoning_result["tamil_response"],
                    "english_translation": reasoning_result["english_translation"],
                    "audio_response": None,
                    "conversation_history": self.reasoning_engine.get_conversation_history(),
                    "error": reasoning_result.get("error", "Unknown reasoning error")
                }
            
            tamil_response = reasoning_result["tamil_response"]
            english_translation = reasoning_result["english_translation"]
            logger.info(f"Generated response: {tamil_response}")
            
            # Step 3: Text-to-Speech
            tts_result = self.text_to_speech.convert_to_speech(tamil_response)
            
            if not tts_result["success"]:
                logger.warning(f"TTS failed: {tts_result.get('error')}")
                # Continue without audio response
                audio_response = None
            else:
                audio_response = tts_result["audio_path"]
                logger.info(f"Generated audio: {audio_response}")
            
            # Step 4: Check if we should save complaint
            if self.reasoning_engine.is_complaint_complete():
                save_result = self.save_complaint()
                if save_result["success"]:
                    logger.info("Complaint saved successfully")
                else:
                    logger.warning(f"Failed to save complaint: {save_result.get('error')}")
            
            # Get updated conversation history
            conversation_history = self.reasoning_engine.get_conversation_history()
            
            return {
                "success": True,
                "stage": "completed",
                "tamil_response": tamil_response,
                "english_translation": english_translation,
                "audio_response": audio_response,
                "conversation_history": conversation_history,
                "complaint_info": reasoning_result.get("complaint_info", {}),
                "transcribed_text": transcribed_text
            }
            
        except Exception as e:
            logger.error(f"Voice processing failed: {e}")
            return {
                "success": False,
                "stage": "error",
                "tamil_response": "மன்னிக்கவும், ஒரு பிழை ஏற்பட்டது. மீண்டும் முயற்சிக்கவும்.",
                "english_translation": "Sorry, an error occurred. Please try again.",
                "audio_response": None,
                "conversation_history": self.reasoning_engine.get_conversation_history(),
                "error": str(e)
            }
    
    def process_text_input(self, text_input: str) -> Dict:
        """
        Process text input directly (without speech-to-text).
        
        Args:
            text_input (str): Text input to process
            
        Returns:
            Dict: Processing result
        """
        try:
            logger.info(f"Processing text input: {text_input}")
            
            # Step 1: Reasoning (LLM Response Generation)
            reasoning_result = self.reasoning_engine.generate_response(text_input)
            
            if not reasoning_result["success"]:
                return {
                    "success": False,
                    "stage": "reasoning",
                    "tamil_response": reasoning_result["tamil_response"],
                    "english_translation": reasoning_result["english_translation"],
                    "audio_response": None,
                    "conversation_history": self.reasoning_engine.get_conversation_history(),
                    "error": reasoning_result.get("error", "Unknown reasoning error")
                }
            
            tamil_response = reasoning_result["tamil_response"]
            english_translation = reasoning_result["english_translation"]
            
            # Step 2: Text-to-Speech
            tts_result = self.text_to_speech.convert_to_speech(tamil_response)
            
            audio_response = None
            if tts_result["success"]:
                audio_response = tts_result["audio_path"]
            
            # Step 3: Check if we should save complaint
            if self.reasoning_engine.is_complaint_complete():
                save_result = self.save_complaint()
                if save_result["success"]:
                    logger.info("Complaint saved successfully")
            
            conversation_history = self.reasoning_engine.get_conversation_history()
            
            return {
                "success": True,
                "stage": "completed",
                "tamil_response": tamil_response,
                "english_translation": english_translation,
                "audio_response": audio_response,
                "conversation_history": conversation_history,
                "complaint_info": reasoning_result.get("complaint_info", {})
            }
            
        except Exception as e:
            logger.error(f"Text processing failed: {e}")
            return {
                "success": False,
                "stage": "error",
                "tamil_response": "மன்னிக்கவும், ஒரு பிழை ஏற்பட்டது. மீண்டும் முயற்சிக்கவும்.",
                "english_translation": "Sorry, an error occurred. Please try again.",
                "audio_response": None,
                "conversation_history": self.reasoning_engine.get_conversation_history(),
                "error": str(e)
            }
    
    def save_complaint(self) -> Dict:
        """
        Save the collected complaint information to JSON file.
        
        Returns:
            Dict: Save result
        """
        try:
            complaint_info = self.reasoning_engine.get_complaint_summary()
            
            if not complaint_info["is_complete"]:
                return {
                    "success": False,
                    "error": "Incomplete complaint information"
                }
            
            # Load existing complaints
            with open(self.complaints_file, 'r', encoding='utf-8') as f:
                complaints = json.load(f)
            
            # Create new complaint entry
            complaint = {
                "id": len(complaints) + 1,
                "timestamp": datetime.datetime.now().isoformat(),
                "name": complaint_info["name"],
                "pf_number": complaint_info["pf_number"],
                "issue": complaint_info["issue"],
                "conversation_history": self.reasoning_engine.get_conversation_state()["conversation_history"]
            }
            
            # Add to complaints list
            complaints.append(complaint)
            
            # Save back to file
            with open(self.complaints_file, 'w', encoding='utf-8') as f:
                json.dump(complaints, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Complaint saved with ID: {complaint['id']}")
            
            # Reset conversation state
            self.reasoning_engine.reset_conversation()
            
            return {
                "success": True,
                "complaint_id": complaint["id"],
                "message": "Complaint saved successfully"
            }
            
        except Exception as e:
            logger.error(f"Failed to save complaint: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def reset_conversation(self):
        """Reset the conversation state."""
        self.reasoning_engine.reset_conversation()
        logger.info("Conversation reset")
    
    def get_conversation_history(self) -> str:
        """Get formatted conversation history."""
        return self.reasoning_engine.get_conversation_history()
    
    def get_conversation_state(self) -> Dict:
        """Get current conversation state."""
        return self.reasoning_engine.get_conversation_state()
    
    def get_complaint_summary(self) -> Dict:
        """Get current complaint summary."""
        return self.reasoning_engine.get_complaint_summary()
    
    def get_system_status(self) -> Dict:
        """
        Get the status of all system components.
        
        Returns:
            Dict: System status information
        """
        try:
            # Check STT component
            stt_status = {
                "model_loaded": self.speech_to_text.whisper_model is not None,
                "model_name": self.speech_to_text.model_name,
                "supported_languages": self.speech_to_text.get_supported_languages()
            }
            
            # Check Reasoning component
            reasoning_status = {
                "model_name": self.reasoning_engine.ollama_model,
                "conversation_active": len(self.reasoning_engine.conversation_state["conversation_history"]) > 0,
                "complaint_complete": self.reasoning_engine.is_complaint_complete()
            }
            
            # Check TTS component
            tts_status = {
                "language": self.text_to_speech.language,
                "slow_mode": self.text_to_speech.slow,
                "supported_languages": self.text_to_speech.get_supported_languages(),
                "temp_files_count": len(self.text_to_speech.temp_files)
            }
            
            # Check complaints file
            complaints_status = {
                "file_exists": os.path.exists(self.complaints_file),
                "file_path": self.complaints_file
            }
            
            if complaints_status["file_exists"]:
                try:
                    with open(self.complaints_file, 'r', encoding='utf-8') as f:
                        complaints = json.load(f)
                    complaints_status["total_complaints"] = len(complaints)
                except Exception as e:
                    complaints_status["error"] = str(e)
            
            return {
                "overall_status": "healthy",
                "components": {
                    "speech_to_text": stt_status,
                    "reasoning_engine": reasoning_status,
                    "text_to_speech": tts_status,
                    "complaints_storage": complaints_status
                },
                "timestamp": datetime.datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get system status: {e}")
            return {
                "overall_status": "error",
                "error": str(e),
                "timestamp": datetime.datetime.now().isoformat()
            }
    
    def cleanup(self):
        """Clean up resources and temporary files."""
        try:
            self.text_to_speech.cleanup_temp_files()
            logger.info("Cleanup completed")
        except Exception as e:
            logger.error(f"Cleanup failed: {e}")
    
    def reload_components(self):
        """Reload all components (useful for debugging)."""
        try:
            logger.info("Reloading all components...")
            
            # Reload STT
            self.speech_to_text.reload_model()
            
            # Reload Reasoning (check model availability)
            self.reasoning_engine._check_ollama_model()
            
            # TTS doesn't need reloading
            
            logger.info("All components reloaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to reload components: {e}")
            raise
