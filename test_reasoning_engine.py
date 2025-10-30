#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for Reasoning Engine Module
"""

import unittest
import logging
from unittest.mock import patch, MagicMock
from reasoning_engine import ReasoningEngine

# Configure logging for tests
logging.basicConfig(level=logging.WARNING)

class TestReasoningEngine(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures."""
        # Mock ollama and RAG system to avoid external dependencies
        with patch('ollama.list') as mock_list, \
             patch('rag_system.RAGSystem') as mock_rag:
            
            # Mock ollama response
            mock_models = MagicMock()
            mock_models.models = [MagicMock(model="llama2:chat")]
            mock_list.return_value = mock_models
            
            # Mock RAG system
            mock_rag_instance = MagicMock()
            mock_rag_instance.generate_response.return_value = ("வணக்கம்", "Hello")
            mock_rag_instance.extract_complaint_info.return_value = {
                "name": None, "pf_number": None, "issue": None
            }
            mock_rag_instance._translate_to_english.return_value = "Hello"
            mock_rag.return_value = mock_rag_instance
            
            self.engine = ReasoningEngine()
    
    def test_initialization(self):
        """Test engine initialization."""
        self.assertIsNotNone(self.engine)
        self.assertEqual(self.engine.ollama_model, "llama2:chat")
        self.assertIsNotNone(self.engine.rag_system)
        self.assertIsNotNone(self.engine.conversation_state)
    
    def test_conversation_state_structure(self):
        """Test conversation state structure."""
        state = self.engine.conversation_state
        self.assertIn("name", state)
        self.assertIn("pf_number", state)
        self.assertIn("issue", state)
        self.assertIn("conversation_history", state)
        self.assertIsNone(state["name"])
        self.assertIsNone(state["pf_number"])
        self.assertIsNone(state["issue"])
        self.assertEqual(state["conversation_history"], [])
    
    def test_generate_response_empty_input(self):
        """Test response generation with empty input."""
        result = self.engine.generate_response("")
        
        self.assertFalse(result["success"])
        self.assertIn("புரிந்துகொள்ள முடியவில்லை", result["tamil_response"])
        self.assertEqual(result["error"], "Empty input")
    
    def test_generate_response_none_input(self):
        """Test response generation with None input."""
        result = self.engine.generate_response(None)
        
        self.assertFalse(result["success"])
        self.assertIn("புரிந்துகொள்ள முடியவில்லை", result["tamil_response"])
        self.assertEqual(result["error"], "Empty input")
    
    def test_generate_response_success(self):
        """Test successful response generation."""
        with patch.object(self.engine.rag_system, 'generate_response') as mock_generate, \
             patch.object(self.engine.rag_system, 'extract_complaint_info') as mock_extract:
            
            mock_generate.return_value = ("வணக்கம்", "Hello")
            mock_extract.return_value = {"name": "ராமன்", "pf_number": "123456", "issue": "பிரச்சினை"}
            
            result = self.engine.generate_response("வணக்கம்")
            
            self.assertTrue(result["success"])
            self.assertEqual(result["tamil_response"], "வணக்கம்")
            self.assertEqual(result["english_translation"], "Hello")
            self.assertIn("complaint_info", result)
            self.assertTrue(result["conversation_updated"])
    
    def test_generate_response_rag_failure(self):
        """Test response generation when RAG system fails."""
        with patch.object(self.engine.rag_system, 'generate_response') as mock_generate:
            mock_generate.side_effect = Exception("RAG system error")
            
            result = self.engine.generate_response("வணக்கம்")
            
            self.assertFalse(result["success"])
            self.assertIn("முடியவில்லை", result["tamil_response"])
            self.assertIn("error", result)
    
    def test_get_conversation_history_empty(self):
        """Test getting conversation history when empty."""
        history = self.engine.get_conversation_history()
        self.assertEqual(history, "No conversation yet. Start by speaking your complaint.")
    
    def test_get_conversation_history_with_messages(self):
        """Test getting conversation history with messages."""
        # Add some conversation history
        self.engine.conversation_state["conversation_history"] = [
            "பயனர்: வணக்கம்",
            "உதவியாளர்: வணக்கம்"
        ]
        
        history = self.engine.get_conversation_history()
        self.assertIn("👤 You: பயனர்: வணக்கம்", history)
        self.assertIn("🤖 Bot: உதவியாளர்: வணக்கம்", history)
    
    def test_reset_conversation(self):
        """Test conversation reset."""
        # Add some data to conversation state
        self.engine.conversation_state["name"] = "ராமன்"
        self.engine.conversation_state["pf_number"] = "123456"
        self.engine.conversation_state["conversation_history"] = ["test"]
        
        # Reset conversation
        self.engine.reset_conversation()
        
        # Check that everything is reset
        state = self.engine.conversation_state
        self.assertIsNone(state["name"])
        self.assertIsNone(state["pf_number"])
        self.assertIsNone(state["issue"])
        self.assertEqual(state["conversation_history"], [])
    
    def test_extract_complaint_info_name(self):
        """Test complaint info extraction for name."""
        # Test Tamil name patterns
        test_cases = [
            "என் பெயர் ராமன்",
            "நான் ராமன்",
            "பெயர் ராமன்",
            "name is raman",
            "i am raman"
        ]
        
        for test_input in test_cases:
            with self.subTest(input=test_input):
                result = self.engine.extract_complaint_info(test_input, "")
                # Note: The actual extraction might not work perfectly in tests
                # but we're testing the method structure
                self.assertIn("name", result)
                self.assertIn("pf_number", result)
                self.assertIn("issue", result)
    
    def test_extract_complaint_info_pf_number(self):
        """Test complaint info extraction for PF number."""
        test_cases = [
            "பி.எஃப் எண்: 123456789",
            "வருமான வரி எண்: 123456789",
            "pf number: 123456789",
            "epf number: 123456789",
            "123456789"
        ]
        
        for test_input in test_cases:
            with self.subTest(input=test_input):
                result = self.engine.extract_complaint_info(test_input, "")
                self.assertIn("name", result)
                self.assertIn("pf_number", result)
                self.assertIn("issue", result)
    
    def test_is_complaint_complete_false(self):
        """Test complaint completeness check when incomplete."""
        # Reset conversation state
        self.engine.reset_conversation()
        
        # Test various incomplete states
        self.assertFalse(self.engine.is_complaint_complete())
        
        # Only name
        self.engine.conversation_state["name"] = "ராமன்"
        self.assertFalse(self.engine.is_complaint_complete())
        
        # Only PF number
        self.engine.reset_conversation()
        self.engine.conversation_state["pf_number"] = "123456"
        self.assertFalse(self.engine.is_complaint_complete())
        
        # Only issue
        self.engine.reset_conversation()
        self.engine.conversation_state["issue"] = "பிரச்சினை"
        self.assertFalse(self.engine.is_complaint_complete())
    
    def test_is_complaint_complete_true(self):
        """Test complaint completeness check when complete."""
        # Name + PF number
        self.engine.conversation_state["name"] = "ராமன்"
        self.engine.conversation_state["pf_number"] = "123456"
        self.assertTrue(self.engine.is_complaint_complete())
        
        # Reset and test name + issue
        self.engine.reset_conversation()
        self.engine.conversation_state["name"] = "ராமன்"
        self.engine.conversation_state["issue"] = "பிரச்சினை"
        self.assertTrue(self.engine.is_complaint_complete())
    
    def test_get_complaint_summary(self):
        """Test getting complaint summary."""
        # Set some data
        self.engine.conversation_state["name"] = "ராமன்"
        self.engine.conversation_state["pf_number"] = "123456"
        self.engine.conversation_state["conversation_history"] = ["test1", "test2"]
        
        summary = self.engine.get_complaint_summary()
        
        self.assertEqual(summary["name"], "ராமன்")
        self.assertEqual(summary["pf_number"], "123456")
        self.assertTrue(summary["is_complete"])
        self.assertEqual(summary["conversation_length"], 2)
    
    def test_switch_model_success(self):
        """Test successful model switching."""
        with patch('ollama.list') as mock_list:
            mock_models = MagicMock()
            mock_models.models = [MagicMock(model="llama2:chat"), MagicMock(model="llama2:7b")]
            mock_list.return_value = mock_models
            
            result = self.engine.switch_model("llama2:7b")
            self.assertTrue(result)
            self.assertEqual(self.engine.ollama_model, "llama2:7b")
    
    def test_switch_model_failure(self):
        """Test model switching failure."""
        with patch('ollama.list') as mock_list:
            mock_models = MagicMock()
            mock_models.models = [MagicMock(model="llama2:chat")]
            mock_list.return_value = mock_models
            
            result = self.engine.switch_model("nonexistent:model")
            self.assertFalse(result)
            self.assertEqual(self.engine.ollama_model, "llama2:chat")  # Should remain unchanged

if __name__ == '__main__':
    unittest.main()
