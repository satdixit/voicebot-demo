#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for Bot Orchestrator Module
"""

import unittest
import os
import tempfile
import json
import logging
from unittest.mock import patch, MagicMock, mock_open
from bot_orchestrator import TamilPFBotOrchestrator

# Configure logging for tests
logging.basicConfig(level=logging.WARNING)

class TestTamilPFBotOrchestrator(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures."""
        # Mock STT processor
        self.mock_stt = MagicMock()
        self.mock_stt.transcribe_audio.return_value = {
            "success": True,
            "text": "வணக்கம்",
            "language": "ta"
        }
        self.mock_stt.get_supported_languages.return_value = ["ta", "en", "hi"]
        
        # Mock Reasoning engine
        self.mock_reasoning = MagicMock()
        self.mock_reasoning.generate_response.return_value = {
            "success": True,
            "tamil_response": "வணக்கம்",
            "english_translation": "Hello",
            "complaint_info": {"name": None, "pf_number": None, "issue": None}
        }
        self.mock_reasoning.get_conversation_history.return_value = "No conversation yet"
        self.mock_reasoning.get_conversation_state.return_value = {
            "name": None, "pf_number": None, "issue": None, "conversation_history": []
        }
        self.mock_reasoning.is_complaint_complete.return_value = False
        self.mock_reasoning.get_complaint_summary.return_value = {
            "name": None, "pf_number": None, "issue": None, "is_complete": False, "conversation_length": 0
        }
        
        # Mock TTS processor
        self.mock_tts = MagicMock()
        self.mock_tts.convert_to_speech.return_value = {
            "success": True,
            "audio_path": "/tmp/test.mp3"
        }
        self.mock_tts.get_supported_languages.return_value = {"ta": "Tamil", "en": "English"}
        self.mock_tts.temp_files = []
        
        # Mock all external dependencies and create orchestrator
        with patch('speech_to_text.SpeechToTextProcessor', return_value=self.mock_stt), \
             patch('reasoning_engine.ReasoningEngine', return_value=self.mock_reasoning), \
             patch('text_to_speech.TextToSpeechProcessor', return_value=self.mock_tts), \
             patch('builtins.open', mock_open(read_data='[]')), \
             patch('os.path.exists', return_value=True):
            
            self.orchestrator = TamilPFBotOrchestrator()
    
    def test_initialization(self):
        """Test orchestrator initialization."""
        self.assertIsNotNone(self.orchestrator)
        self.assertIsNotNone(self.orchestrator.speech_to_text)
        self.assertIsNotNone(self.orchestrator.reasoning_engine)
        self.assertIsNotNone(self.orchestrator.text_to_speech)
        self.assertEqual(self.orchestrator.complaints_file, "complaints.json")
    
    def test_setup_complaints_file_existing(self):
        """Test setup when complaints file already exists."""
        with patch('os.path.exists', return_value=True):
            # Should not try to create file
            with patch('builtins.open') as mock_file:
                orchestrator = TamilPFBotOrchestrator()
                mock_file.assert_not_called()
    
    def test_setup_complaints_file_new(self):
        """Test setup when complaints file doesn't exist."""
        with patch('os.path.exists', return_value=False):
            with patch('builtins.open', mock_open()) as mock_file:
                orchestrator = TamilPFBotOrchestrator()
                mock_file.assert_called_once_with("complaints.json", 'w', encoding='utf-8')
    
    def test_process_voice_input_success(self):
        """Test successful voice input processing."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(b"fake audio data")
            audio_path = tmp_file.name
        
        try:
            result = self.orchestrator.process_voice_input(audio_path)
            
            self.assertTrue(result["success"])
            self.assertEqual(result["stage"], "completed")
            self.assertEqual(result["tamil_response"], "வணக்கம்")
            self.assertEqual(result["english_translation"], "Hello")
            self.assertIsNotNone(result["audio_response"])
            self.assertIn("conversation_history", result)
            
            # Verify all components were called
            self.mock_stt.transcribe_audio.assert_called_once_with(audio_path)
            self.mock_reasoning.generate_response.assert_called_once()
            self.mock_tts.convert_to_speech.assert_called_once()
        finally:
            os.unlink(audio_path)
    
    def test_process_voice_input_stt_failure(self):
        """Test voice input processing when STT fails."""
        self.mock_stt.transcribe_audio.return_value = {
            "success": False,
            "text": "ஆடியோ புரிந்துகொள்ள முடியவில்லை",
            "error": "STT error"
        }
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(b"fake audio data")
            audio_path = tmp_file.name
        
        try:
            result = self.orchestrator.process_voice_input(audio_path)
            
            self.assertFalse(result["success"])
            self.assertEqual(result["stage"], "speech_to_text")
            self.assertIn("ஆடியோ புரிந்துகொள்ள முடியவில்லை", result["tamil_response"])
            self.assertEqual(result["error"], "STT error")
            
            # Reasoning and TTS should not be called
            self.mock_reasoning.generate_response.assert_not_called()
            self.mock_tts.convert_to_speech.assert_not_called()
        finally:
            os.unlink(audio_path)
    
    def test_process_voice_input_reasoning_failure(self):
        """Test voice input processing when reasoning fails."""
        self.mock_reasoning.generate_response.return_value = {
            "success": False,
            "tamil_response": "முடியவில்லை",
            "english_translation": "Failed",
            "error": "Reasoning error"
        }
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(b"fake audio data")
            audio_path = tmp_file.name
        
        try:
            result = self.orchestrator.process_voice_input(audio_path)
            
            self.assertFalse(result["success"])
            self.assertEqual(result["stage"], "reasoning")
            self.assertEqual(result["tamil_response"], "முடியவில்லை")
            self.assertEqual(result["error"], "Reasoning error")
            
            # TTS should not be called
            self.mock_tts.convert_to_speech.assert_not_called()
        finally:
            os.unlink(audio_path)
    
    def test_process_voice_input_tts_failure(self):
        """Test voice input processing when TTS fails."""
        self.mock_tts.convert_to_speech.return_value = {
            "success": False,
            "audio_path": None,
            "error": "TTS error"
        }
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(b"fake audio data")
            audio_path = tmp_file.name
        
        try:
            result = self.orchestrator.process_voice_input(audio_path)
            
            # Should still be successful, just without audio
            self.assertTrue(result["success"])
            self.assertEqual(result["stage"], "completed")
            self.assertIsNone(result["audio_response"])
        finally:
            os.unlink(audio_path)
    
    def test_process_text_input_success(self):
        """Test successful text input processing."""
        result = self.orchestrator.process_text_input("வணக்கம்")
        
        self.assertTrue(result["success"])
        self.assertEqual(result["stage"], "completed")
        self.assertEqual(result["tamil_response"], "வணக்கம்")
        self.assertEqual(result["english_translation"], "Hello")
        
        # STT should not be called for text input
        self.mock_stt.transcribe_audio.assert_not_called()
        self.mock_reasoning.generate_response.assert_called_once()
        self.mock_tts.convert_to_speech.assert_called_once()
    
    def test_save_complaint_success(self):
        """Test successful complaint saving."""
        # Mock complaint as complete
        self.mock_reasoning.get_complaint_summary.return_value = {
            "name": "ராமன்",
            "pf_number": "123456",
            "issue": "பிரச்சினை",
            "is_complete": True,
            "conversation_length": 2
        }
        
        # Mock file operations
        with patch('builtins.open', mock_open(read_data='[]')), \
             patch('json.load', return_value=[]), \
             patch('json.dump') as mock_dump:
            
            result = self.orchestrator.save_complaint()
            
            self.assertTrue(result["success"])
            self.assertEqual(result["complaint_id"], 1)
            self.assertIn("saved successfully", result["message"])
            
            # Verify conversation was reset
            self.mock_reasoning.reset_conversation.assert_called_once()
    
    def test_save_complaint_incomplete(self):
        """Test complaint saving when complaint is incomplete."""
        # Mock complaint as incomplete
        self.mock_reasoning.get_complaint_summary.return_value = {
            "name": "ராமன்",
            "pf_number": None,
            "issue": None,
            "is_complete": False,
            "conversation_length": 1
        }
        
        result = self.orchestrator.save_complaint()
        
        self.assertFalse(result["success"])
        self.assertEqual(result["error"], "Incomplete complaint information")
    
    def test_reset_conversation(self):
        """Test conversation reset."""
        self.orchestrator.reset_conversation()
        self.mock_reasoning.reset_conversation.assert_called_once()
    
    def test_get_conversation_history(self):
        """Test getting conversation history."""
        history = self.orchestrator.get_conversation_history()
        self.assertEqual(history, "No conversation yet")
        self.mock_reasoning.get_conversation_history.assert_called_once()
    
    def test_get_conversation_state(self):
        """Test getting conversation state."""
        state = self.orchestrator.get_conversation_state()
        self.assertIsInstance(state, dict)
        self.mock_reasoning.get_conversation_state.assert_called_once()
    
    def test_get_complaint_summary(self):
        """Test getting complaint summary."""
        summary = self.orchestrator.get_complaint_summary()
        self.assertIsInstance(summary, dict)
        self.mock_reasoning.get_complaint_summary.assert_called_once()
    
    def test_get_system_status(self):
        """Test getting system status."""
        with patch('os.path.exists', return_value=True), \
             patch('builtins.open', mock_open(read_data='[]')), \
             patch('json.load', return_value=[]):
            
            status = self.orchestrator.get_system_status()
            
            self.assertIn("overall_status", status)
            self.assertIn("components", status)
            self.assertIn("timestamp", status)
            self.assertEqual(status["overall_status"], "healthy")
    
    def test_cleanup(self):
        """Test cleanup functionality."""
        self.orchestrator.cleanup()
        self.mock_tts.cleanup_temp_files.assert_called_once()
    
    def test_reload_components(self):
        """Test component reloading."""
        with patch.object(self.mock_stt, 'reload_model'), \
             patch.object(self.mock_reasoning, '_check_ollama_model'):
            
            self.orchestrator.reload_components()
            
            self.mock_stt.reload_model.assert_called_once()
            self.mock_reasoning._check_ollama_model.assert_called_once()
    
    def test_process_voice_input_exception(self):
        """Test voice input processing with exception."""
        self.mock_stt.transcribe_audio.side_effect = Exception("Unexpected error")
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(b"fake audio data")
            audio_path = tmp_file.name
        
        try:
            result = self.orchestrator.process_voice_input(audio_path)
            
            self.assertFalse(result["success"])
            self.assertEqual(result["stage"], "error")
            self.assertIn("பிழை ஏற்பட்டது", result["tamil_response"])
            self.assertIn("error", result)
        finally:
            os.unlink(audio_path)

if __name__ == '__main__':
    unittest.main()
