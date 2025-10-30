#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for Text-to-Speech Module
"""

import unittest
import os
import tempfile
import logging
from unittest.mock import patch, MagicMock
from text_to_speech import TextToSpeechProcessor

# Configure logging for tests
logging.basicConfig(level=logging.WARNING)

class TestTextToSpeechProcessor(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures."""
        self.processor = TextToSpeechProcessor()
    
    def test_initialization(self):
        """Test processor initialization."""
        self.assertIsNotNone(self.processor)
        self.assertEqual(self.processor.language, "ta")
        self.assertFalse(self.processor.slow)
        self.assertEqual(self.processor.temp_files, [])
    
    def test_initialization_custom_params(self):
        """Test processor initialization with custom parameters."""
        processor = TextToSpeechProcessor(language="en", slow=True)
        self.assertEqual(processor.language, "en")
        self.assertTrue(processor.slow)
    
    def test_validate_text_empty(self):
        """Test text validation with empty text."""
        result = self.processor.validate_text("")
        self.assertFalse(result["valid"])
        self.assertEqual(result["error"], "Empty text")
    
    def test_validate_text_whitespace_only(self):
        """Test text validation with whitespace-only text."""
        result = self.processor.validate_text("   \n\t   ")
        self.assertFalse(result["valid"])
        self.assertEqual(result["error"], "Text contains only whitespace")
    
    def test_validate_text_too_long(self):
        """Test text validation with text that's too long."""
        long_text = "a" * 5001  # Exceeds gTTS limit
        result = self.processor.validate_text(long_text)
        self.assertFalse(result["valid"])
        self.assertIn("too long", result["error"])
    
    def test_validate_text_problematic_chars(self):
        """Test text validation with problematic characters."""
        result = self.processor.validate_text("Hello <world> & 'test'")
        self.assertFalse(result["valid"])
        self.assertIn("problematic characters", result["error"])
    
    def test_validate_text_valid(self):
        """Test text validation with valid text."""
        result = self.processor.validate_text("வணக்கம்")
        self.assertTrue(result["valid"])
        self.assertEqual(result["text_length"], 7)  # "வணக்கம்" has 7 characters
        self.assertEqual(result["word_count"], 1)
    
    def test_get_supported_languages(self):
        """Test getting supported languages."""
        languages = self.processor.get_supported_languages()
        self.assertIsInstance(languages, dict)
        self.assertIn("ta", languages)
        self.assertIn("en", languages)
        self.assertEqual(languages["ta"], "Tamil")
        self.assertEqual(languages["en"], "English")
    
    def test_set_language_valid(self):
        """Test setting valid language."""
        result = self.processor.set_language("en")
        self.assertTrue(result)
        self.assertEqual(self.processor.language, "en")
    
    def test_set_language_invalid(self):
        """Test setting invalid language."""
        result = self.processor.set_language("invalid")
        self.assertFalse(result)
        self.assertEqual(self.processor.language, "ta")  # Should remain unchanged
    
    def test_set_speed(self):
        """Test setting speech speed."""
        self.processor.set_speed(True)
        self.assertTrue(self.processor.slow)
        
        self.processor.set_speed(False)
        self.assertFalse(self.processor.slow)
    
    def test_get_audio_info_nonexistent_file(self):
        """Test getting audio info for nonexistent file."""
        result = self.processor.get_audio_info("nonexistent.mp3")
        self.assertFalse(result["success"])
        self.assertEqual(result["error"], "File does not exist")
    
    def test_get_audio_info_existing_file(self):
        """Test getting audio info for existing file."""
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_file:
            tmp_file.write(b"fake audio data")
            tmp_file_path = tmp_file.name
        
        try:
            result = self.processor.get_audio_info(tmp_file_path)
            self.assertTrue(result["success"])
            self.assertEqual(result["file_path"], tmp_file_path)
            self.assertEqual(result["file_extension"], ".mp3")
            self.assertTrue(result["is_audio_file"])
            self.assertGreater(result["file_size"], 0)
        finally:
            os.unlink(tmp_file_path)
    
    @patch('text_to_speech.gTTS')
    def test_convert_to_speech_success(self, mock_gtts):
        """Test successful text-to-speech conversion."""
        # Mock gTTS
        mock_tts_instance = MagicMock()
        mock_gtts.return_value = mock_tts_instance
        
        # Mock file operations
        with patch('tempfile.NamedTemporaryFile') as mock_temp, \
             patch('os.path.exists', return_value=True), \
             patch('os.path.getsize', return_value=1024):
            
            mock_temp_file = MagicMock()
            mock_temp_file.name = "/tmp/test.mp3"
            mock_temp.return_value.__enter__.return_value = mock_temp_file
            
            result = self.processor.convert_to_speech("வணக்கம்")
            
            self.assertTrue(result["success"])
            self.assertIsNotNone(result["audio_path"])
            self.assertEqual(result["language"], "ta")
            self.assertFalse(result["slow"])
            self.assertGreater(result["file_size"], 0)
            
            # Verify gTTS was called correctly
            mock_gtts.assert_called_once_with(text="வணக்கம்", lang="ta", slow=False)
            mock_tts_instance.save.assert_called_once()
    
    @patch('text_to_speech.gTTS')
    def test_convert_to_speech_with_custom_path(self, mock_gtts):
        """Test text-to-speech conversion with custom output path."""
        mock_tts_instance = MagicMock()
        mock_gtts.return_value = mock_tts_instance
        
        with patch('os.path.exists', return_value=True), \
             patch('os.path.getsize', return_value=1024):
            
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_file:
                custom_path = tmp_file.name
            
            try:
                result = self.processor.convert_to_speech("வணக்கம்", custom_path)
                
                self.assertTrue(result["success"])
                self.assertEqual(result["audio_path"], custom_path)
            finally:
                if os.path.exists(custom_path):
                    os.unlink(custom_path)
    
    def test_convert_to_speech_empty_text(self):
        """Test text-to-speech conversion with empty text."""
        result = self.processor.convert_to_speech("")
        
        self.assertFalse(result["success"])
        self.assertIsNone(result["audio_path"])
        self.assertEqual(result["error"], "Empty text provided")
    
    def test_convert_to_speech_none_text(self):
        """Test text-to-speech conversion with None text."""
        result = self.processor.convert_to_speech(None)
        
        self.assertFalse(result["success"])
        self.assertIsNone(result["audio_path"])
        self.assertEqual(result["error"], "Empty text provided")
    
    @patch('text_to_speech.gTTS')
    def test_convert_to_speech_gtts_exception(self, mock_gtts):
        """Test text-to-speech conversion when gTTS raises exception."""
        mock_gtts.side_effect = Exception("gTTS error")
        
        # Mock file operations
        with patch('tempfile.NamedTemporaryFile') as mock_temp:
            mock_temp_file = MagicMock()
            mock_temp_file.name = "/tmp/test.mp3"
            mock_temp.return_value.__enter__.return_value = mock_temp_file
            
            result = self.processor.convert_to_speech("வணக்கம்")
            
            self.assertFalse(result["success"])
            self.assertIsNone(result["audio_path"])
            self.assertEqual(result["error"], "gTTS error")
    
    @patch('text_to_speech.gTTS')
    def test_convert_multiple_texts_success(self, mock_gtts):
        """Test converting multiple texts to speech."""
        mock_tts_instance = MagicMock()
        mock_gtts.return_value = mock_tts_instance
        
        # Mock file operations
        with patch('tempfile.NamedTemporaryFile') as mock_temp, \
             patch('os.path.exists', return_value=True), \
             patch('os.path.getsize', return_value=1024):
            
            mock_temp_file = MagicMock()
            mock_temp_file.name = "/tmp/test.mp3"
            mock_temp.return_value.__enter__.return_value = mock_temp_file
            
            texts = ["வணக்கம்", "Hello", "नमस्ते"]
            result = self.processor.convert_multiple_texts(texts)
            
            self.assertTrue(result["success"])
            self.assertEqual(len(result["audio_paths"]), 3)
            self.assertEqual(result["total_texts"], 3)
            self.assertEqual(result["successful_conversions"], 3)
            self.assertEqual(len(result["failed_conversions"]), 0)
    
    def test_convert_multiple_texts_empty_list(self):
        """Test converting multiple texts with empty list."""
        result = self.processor.convert_multiple_texts([])
        
        self.assertFalse(result["success"])
        self.assertEqual(result["error"], "No texts provided")
    
    @patch('text_to_speech.gTTS')
    def test_convert_multiple_texts_with_failures(self, mock_gtts):
        """Test converting multiple texts with some failures."""
        mock_tts_instance = MagicMock()
        mock_gtts.return_value = mock_tts_instance
        
        # Mock file operations
        with patch('tempfile.NamedTemporaryFile') as mock_temp, \
             patch('os.path.exists', return_value=True), \
             patch('os.path.getsize', return_value=1024):
            
            mock_temp_file = MagicMock()
            mock_temp_file.name = "/tmp/test.mp3"
            mock_temp.return_value.__enter__.return_value = mock_temp_file
            
            texts = ["வணக்கம்", "", "Hello"]  # One empty text
            result = self.processor.convert_multiple_texts(texts)
            
            self.assertTrue(result["success"])  # At least one success
            self.assertEqual(len(result["audio_paths"]), 2)  # Two successful conversions
            self.assertEqual(len(result["failed_conversions"]), 1)  # One failure
    
    def test_cleanup_temp_files(self):
        """Test cleanup of temporary files."""
        # Add some fake temp files to the list
        self.processor.temp_files = ["temp1.mp3", "temp2.mp3"]
        
        # Mock os.path.exists and os.remove
        with patch('os.path.exists') as mock_exists, \
             patch('os.remove') as mock_remove:
            
            mock_exists.return_value = True
            mock_remove.return_value = None
            
            self.processor.cleanup_temp_files()
            
            # Should have tried to remove both files
            self.assertEqual(mock_remove.call_count, 2)
            self.assertEqual(len(self.processor.temp_files), 0)
    
    def test_cleanup_temp_files_with_errors(self):
        """Test cleanup of temporary files with some errors."""
        # Add some fake temp files to the list
        self.processor.temp_files = ["temp1.mp3", "temp2.mp3"]
        
        # Mock os.path.exists and os.remove with one error
        with patch('os.path.exists') as mock_exists, \
             patch('os.remove') as mock_remove:
            
            mock_exists.return_value = True
            mock_remove.side_effect = [None, OSError("Permission denied")]
            
            self.processor.cleanup_temp_files()
            
            # Should have tried to remove both files
            self.assertEqual(mock_remove.call_count, 2)
            self.assertEqual(len(self.processor.temp_files), 0)

if __name__ == '__main__':
    unittest.main()
