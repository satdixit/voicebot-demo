#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Speech-to-Text Module for Tamil PF Bot
Handles audio transcription using Whisper model
"""

import whisper
import logging
import os

logger = logging.getLogger(__name__)

class SpeechToTextProcessor:
    def __init__(self, model_name="base"):
        """
        Initialize the speech-to-text processor.
        
        Args:
            model_name (str): Whisper model name (tiny, base, small, medium, large)
        """
        self.model_name = model_name
        self.whisper_model = None
        self._load_model()
    
    def _load_model(self):
        """Load the Whisper model for Tamil speech recognition."""
        try:
            logger.info(f"Loading Whisper model: {self.model_name}")
            self.whisper_model = whisper.load_model(self.model_name)
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise
    
    def transcribe_audio(self, audio_file_path, language="ta"):
        """
        Convert Tamil speech to text using Whisper.
        
        Args:
            audio_file_path (str): Path to the audio file
            language (str): Language code (default: "ta" for Tamil)
            
        Returns:
            dict: Transcription result with text and metadata
        """
        try:
            if audio_file_path is None or not os.path.exists(audio_file_path):
                return {
                    "success": False,
                    "text": "ஆடியோ கோப்பு கிடைக்கவில்லை. மீண்டும் முயற்சிக்கவும்.",
                    "error": "Audio file not found"
                }
            
            logger.info(f"Transcribing audio file: {audio_file_path}")
            result = self.whisper_model.transcribe(audio_file_path, language=language)
            
            transcribed_text = result["text"].strip()
            logger.info(f"Transcribed text: {transcribed_text}")
            
            return {
                "success": True,
                "text": transcribed_text,
                "language": result.get("language", language),
                "segments": result.get("segments", []),
                "raw_result": result
            }
            
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return {
                "success": False,
                "text": "ஆடியோ புரிந்துகொள்ள முடியவில்லை. மீண்டும் முயற்சிக்கவும்.",
                "error": str(e)
            }
    
    def is_audio_file_valid(self, audio_file_path):
        """
        Check if the audio file is valid and accessible.
        
        Args:
            audio_file_path (str): Path to the audio file
            
        Returns:
            bool: True if file is valid, False otherwise
        """
        if not audio_file_path:
            return False
        
        if not os.path.exists(audio_file_path):
            logger.warning(f"Audio file does not exist: {audio_file_path}")
            return False
        
        # Check file size (basic validation)
        file_size = os.path.getsize(audio_file_path)
        if file_size == 0:
            logger.warning(f"Audio file is empty: {audio_file_path}")
            return False
        
        # Check file extension
        valid_extensions = ['.wav', '.mp3', '.m4a', '.flac', '.ogg']
        file_ext = os.path.splitext(audio_file_path)[1].lower()
        if file_ext not in valid_extensions:
            logger.warning(f"Unsupported audio format: {file_ext}")
            return False
        
        return True
    
    def get_supported_languages(self):
        """
        Get list of supported languages by Whisper.
        
        Returns:
            list: List of supported language codes
        """
        return [
            "ta",  # Tamil
            "en",  # English
            "hi",  # Hindi
            "te",  # Telugu
            "kn",  # Kannada
            "ml",  # Malayalam
            "bn",  # Bengali
            "gu",  # Gujarati
            "pa",  # Punjabi
            "or",  # Odia
            "as",  # Assamese
        ]
    
    def reload_model(self, model_name=None):
        """
        Reload the Whisper model with optional new model name.
        
        Args:
            model_name (str, optional): New model name to load
        """
        if model_name:
            self.model_name = model_name
        
        logger.info(f"Reloading Whisper model: {self.model_name}")
        self._load_model()
