#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for Speech-to-Text Module
"""

import unittest
import os
import tempfile
import logging
from unittest.mock import patch, MagicMock
from speech_to_text import SpeechToTextProcessor

# Configure logging for tests
logging.basicConfig(level=logging.WARNING)

class TestSpeechToTextProcessor(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures."""
        # Mock whisper model to avoid loading during tests
        with patch('whisper.load_model') as mock_load:
            mock_model = MagicMock()
            mock_load.return_value = mock_model
            self.processor = SpeechToTextProcessor(model_name="tiny")
    
    def test_initialization(self):
        """Test processor initialization."""
        self.assertIsNotNone(self.processor)
        self.assertEqual(self.processor.model_name, "tiny")
        self.assertIsNotNone(self.processor.whisper_model)
    
    def test_is_audio_file_valid_valid_file(self):
        """Test audio file validation with valid file."""
        # Create a temporary file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(b"fake audio data")
            tmp_file_path = tmp_file.name
        
        try:
            result = self.processor.is_audio_file_valid(tmp_file_path)
            self.assertTrue(result)
        finally:
            os.unlink(tmp_file_path)
    
    def test_is_audio_file_valid_nonexistent_file(self):
        """Test audio file validation with nonexistent file."""
        result = self.processor.is_audio_file_valid("nonexistent.wav")
        self.assertFalse(result)
    
    def test_is_audio_file_valid_empty_file(self):
        """Test audio file validation with empty file."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file_path = tmp_file.name
        
        try:
            result = self.processor.is_audio_file_valid(tmp_file_path)
            self.assertFalse(result)
        finally:
            os.unlink(tmp_file_path)
    
    def test_is_audio_file_valid_unsupported_format(self):
        """Test audio file validation with unsupported format."""
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tmp_file:
            tmp_file.write(b"fake data")
            tmp_file_path = tmp_file.name
        
        try:
            result = self.processor.is_audio_file_valid(tmp_file_path)
            self.assertFalse(result)
        finally:
            os.unlink(tmp_file_path)
    
    def test_is_audio_file_valid_none_input(self):
        """Test audio file validation with None input."""
        result = self.processor.is_audio_file_valid(None)
        self.assertFalse(result)
    
    def test_get_supported_languages(self):
        """Test getting supported languages."""
        languages = self.processor.get_supported_languages()
        self.assertIsInstance(languages, list)
        self.assertIn("ta", languages)  # Tamil
        self.assertIn("en", languages)  # English
        self.assertIn("hi", languages)  # Hindi
    
    def test_reload_model(self):
        """Test model reloading."""
        with patch('whisper.load_model') as mock_load:
            mock_model = MagicMock()
            mock_load.return_value = mock_model
            
            # Test reload with same model
            self.processor.reload_model()
            self.assertEqual(self.processor.model_name, "tiny")
            
            # Test reload with new model
            self.processor.reload_model("base")
            self.assertEqual(self.processor.model_name, "base")
    
    @patch('whisper.load_model')
    def test_transcribe_audio_nonexistent_file(self, mock_load):
        """Test transcription with nonexistent file."""
        mock_model = MagicMock()
        mock_load.return_value = mock_model
        
        processor = SpeechToTextProcessor()
        result = processor.transcribe_audio("nonexistent.wav")
        
        self.assertFalse(result["success"])
        self.assertIn("கிடைக்கவில்லை", result["text"])
        self.assertEqual(result["error"], "Audio file not found")
    
    @patch('whisper.load_model')
    def test_transcribe_audio_none_input(self, mock_load):
        """Test transcription with None input."""
        mock_model = MagicMock()
        mock_load.return_value = mock_model
        
        processor = SpeechToTextProcessor()
        result = processor.transcribe_audio(None)
        
        self.assertFalse(result["success"])
        self.assertIn("கிடைக்கவில்லை", result["text"])
        self.assertEqual(result["error"], "Audio file not found")
    
    @patch('whisper.load_model')
    def test_transcribe_audio_success(self, mock_load):
        """Test successful transcription."""
        # Mock the whisper model and its transcribe method
        mock_model = MagicMock()
        mock_result = {
            "text": "வணக்கம்",
            "language": "ta",
            "segments": []
        }
        mock_model.transcribe.return_value = mock_result
        mock_load.return_value = mock_model
        
        processor = SpeechToTextProcessor()
        
        # Create a temporary audio file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(b"fake audio data")
            tmp_file_path = tmp_file.name
        
        try:
            result = processor.transcribe_audio(tmp_file_path)
            
            self.assertTrue(result["success"])
            self.assertEqual(result["text"], "வணக்கம்")
            self.assertEqual(result["language"], "ta")
            self.assertIn("segments", result)
            self.assertIn("raw_result", result)
        finally:
            os.unlink(tmp_file_path)
    
    @patch('whisper.load_model')
    def test_transcribe_audio_exception(self, mock_load):
        """Test transcription with exception."""
        mock_model = MagicMock()
        mock_model.transcribe.side_effect = Exception("Transcription failed")
        mock_load.return_value = mock_model
        
        processor = SpeechToTextProcessor()
        
        # Create a temporary audio file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(b"fake audio data")
            tmp_file_path = tmp_file.name
        
        try:
            result = processor.transcribe_audio(tmp_file_path)
            
            self.assertFalse(result["success"])
            self.assertIn("முடியவில்லை", result["text"])
            self.assertEqual(result["error"], "Transcription failed")
        finally:
            os.unlink(tmp_file_path)

if __name__ == '__main__':
    unittest.main()
