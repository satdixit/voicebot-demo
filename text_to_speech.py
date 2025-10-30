#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Text-to-Speech Module for Tamil PF Bot
Handles audio generation using gTTS
"""

import tempfile
import os
import logging
from gtts import gTTS
from typing import Optional, Dict

logger = logging.getLogger(__name__)

class TextToSpeechProcessor:
    def __init__(self, language="ta", slow=False):
        """
        Initialize the text-to-speech processor.
        
        Args:
            language (str): Language code for TTS (default: "ta" for Tamil)
            slow (bool): Whether to speak slowly (default: False)
        """
        self.language = language
        self.slow = slow
        self.temp_files = []  # Track temporary files for cleanup
    
    def convert_to_speech(self, text: str, output_path: Optional[str] = None) -> Dict:
        """
        Convert Tamil text to speech using gTTS.
        
        Args:
            text (str): Text to convert to speech
            output_path (str, optional): Path to save audio file. If None, creates temp file.
            
        Returns:
            Dict: Result with audio file path and metadata
        """
        try:
            if not text or text.strip() == "":
                return {
                    "success": False,
                    "audio_path": None,
                    "error": "Empty text provided"
                }
            
            logger.info(f"Converting text to speech: {text[:50]}...")
            
            # Create output file path
            if output_path is None:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
                    output_path = tmp_file.name
                    self.temp_files.append(output_path)
            
            # Generate speech
            tts = gTTS(text=text, lang=self.language, slow=self.slow)
            tts.save(output_path)
            
            # Verify file was created and has content
            if not os.path.exists(output_path):
                return {
                    "success": False,
                    "audio_path": None,
                    "error": "Audio file was not created"
                }
            
            file_size = os.path.getsize(output_path)
            if file_size == 0:
                return {
                    "success": False,
                    "audio_path": None,
                    "error": "Audio file is empty"
                }
            
            logger.info(f"Text-to-speech conversion completed. File: {output_path}")
            
            return {
                "success": True,
                "audio_path": output_path,
                "file_size": file_size,
                "language": self.language,
                "slow": self.slow
            }
            
        except Exception as e:
            logger.error(f"Text-to-speech failed: {e}")
            return {
                "success": False,
                "audio_path": None,
                "error": str(e)
            }
    
    def convert_multiple_texts(self, texts: list, output_dir: Optional[str] = None) -> Dict:
        """
        Convert multiple texts to speech files.
        
        Args:
            texts (list): List of texts to convert
            output_dir (str, optional): Directory to save audio files
            
        Returns:
            Dict: Results with list of audio file paths
        """
        try:
            if not texts:
                return {
                    "success": False,
                    "audio_paths": [],
                    "error": "No texts provided"
                }
            
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            audio_paths = []
            failed_conversions = []
            
            for i, text in enumerate(texts):
                if not text or text.strip() == "":
                    failed_conversions.append(f"Text {i}: Empty text")
                    continue
                
                # Create output path
                if output_dir:
                    output_path = os.path.join(output_dir, f"speech_{i:03d}.mp3")
                else:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
                        output_path = tmp_file.name
                        self.temp_files.append(output_path)
                
                # Convert to speech
                result = self.convert_to_speech(text, output_path)
                
                if result["success"]:
                    audio_paths.append(result["audio_path"])
                else:
                    failed_conversions.append(f"Text {i}: {result['error']}")
            
            return {
                "success": len(audio_paths) > 0,
                "audio_paths": audio_paths,
                "failed_conversions": failed_conversions,
                "total_texts": len(texts),
                "successful_conversions": len(audio_paths)
            }
            
        except Exception as e:
            logger.error(f"Multiple text-to-speech conversion failed: {e}")
            return {
                "success": False,
                "audio_paths": [],
                "error": str(e)
            }
    
    def get_supported_languages(self) -> Dict[str, str]:
        """
        Get list of supported languages for TTS.
        
        Returns:
            Dict: Language codes and their names
        """
        return {
            "ta": "Tamil",
            "en": "English",
            "hi": "Hindi",
            "te": "Telugu",
            "kn": "Kannada",
            "ml": "Malayalam",
            "bn": "Bengali",
            "gu": "Gujarati",
            "pa": "Punjabi",
            "or": "Odia",
            "as": "Assamese",
            "mr": "Marathi",
            "ne": "Nepali",
            "si": "Sinhala",
            "ur": "Urdu"
        }
    
    def set_language(self, language: str) -> bool:
        """
        Set the language for TTS.
        
        Args:
            language (str): Language code
            
        Returns:
            bool: True if language is supported, False otherwise
        """
        supported_languages = self.get_supported_languages()
        
        if language in supported_languages:
            self.language = language
            logger.info(f"TTS language set to: {supported_languages[language]}")
            return True
        else:
            logger.warning(f"Unsupported language: {language}")
            return False
    
    def set_speed(self, slow: bool):
        """
        Set the speech speed.
        
        Args:
            slow (bool): True for slow speech, False for normal speed
        """
        self.slow = slow
        logger.info(f"TTS speed set to: {'slow' if slow else 'normal'}")
    
    def cleanup_temp_files(self):
        """Clean up temporary audio files."""
        cleaned_count = 0
        
        for temp_file in self.temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
                    cleaned_count += 1
            except Exception as e:
                logger.warning(f"Failed to delete temp file {temp_file}: {e}")
        
        self.temp_files.clear()
        logger.info(f"Cleaned up {cleaned_count} temporary files")
    
    def validate_text(self, text: str) -> Dict:
        """
        Validate text before TTS conversion.
        
        Args:
            text (str): Text to validate
            
        Returns:
            Dict: Validation result
        """
        if not text:
            return {
                "valid": False,
                "error": "Empty text"
            }
        
        if not text.strip():
            return {
                "valid": False,
                "error": "Text contains only whitespace"
            }
        
        # Check text length (gTTS has limits)
        if len(text) > 5000:  # gTTS character limit
            return {
                "valid": False,
                "error": f"Text too long ({len(text)} characters). Maximum: 5000"
            }
        
        # Check for problematic characters
        problematic_chars = ['<', '>', '&', '"', "'"]
        found_chars = [char for char in problematic_chars if char in text]
        
        if found_chars:
            return {
                "valid": False,
                "error": f"Text contains problematic characters: {found_chars}"
            }
        
        return {
            "valid": True,
            "text_length": len(text),
            "word_count": len(text.split())
        }
    
    def get_audio_info(self, audio_path: str) -> Dict:
        """
        Get information about an audio file.
        
        Args:
            audio_path (str): Path to audio file
            
        Returns:
            Dict: Audio file information
        """
        try:
            if not os.path.exists(audio_path):
                return {
                    "success": False,
                    "error": "File does not exist"
                }
            
            file_size = os.path.getsize(audio_path)
            file_extension = os.path.splitext(audio_path)[1].lower()
            
            return {
                "success": True,
                "file_path": audio_path,
                "file_size": file_size,
                "file_extension": file_extension,
                "is_audio_file": file_extension in ['.mp3', '.wav', '.m4a', '.flac', '.ogg']
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
