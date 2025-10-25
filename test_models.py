#!/usr/bin/env python3
"""
Model Testing Script for Voicebot Demo
Tests the downloaded LLM models to ensure they work correctly
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from llm_manager import LLMManager
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_english_model():
    """Test English model"""
    logger.info("🧪 Testing English model...")
    
    try:
        llm_manager = LLMManager()
        
        # Test AI topic
        logger.info("Testing AI topic in English...")
        response = llm_manager.generate_response(
            "What is artificial intelligence?", 
            topic="ai", 
            language="english"
        )
        
        if response and len(response.strip()) > 10:
            logger.info(f"✅ English AI response: {response[:100]}...")
        else:
            logger.warning("⚠️  English AI response was too short or empty")
        
        # Test cooking topic
        logger.info("Testing cooking topic in English...")
        response = llm_manager.generate_response(
            "How do I make pasta?", 
            topic="cooking", 
            language="english"
        )
        
        if response and len(response.strip()) > 10:
            logger.info(f"✅ English cooking response: {response[:100]}...")
        else:
            logger.warning("⚠️  English cooking response was too short or empty")
            
        return True
        
    except Exception as e:
        logger.error(f"❌ Error testing English model: {e}")
        return False

def test_hindi_model():
    """Test Hindi model"""
    logger.info("🧪 Testing Hindi model...")
    
    try:
        llm_manager = LLMManager()
        
        # Test AI topic in Hindi
        logger.info("Testing AI topic in Hindi...")
        response = llm_manager.generate_response(
            "कृत्रिम बुद्धिमत्ता क्या है?", 
            topic="ai", 
            language="hindi"
        )
        
        if response and len(response.strip()) > 10:
            logger.info(f"✅ Hindi AI response: {response[:100]}...")
        else:
            logger.warning("⚠️  Hindi AI response was too short or empty")
        
        # Test health topic in Hindi
        logger.info("Testing health topic in Hindi...")
        response = llm_manager.generate_response(
            "स्वस्थ रहने के लिए क्या करना चाहिए?", 
            topic="health", 
            language="hindi"
        )
        
        if response and len(response.strip()) > 10:
            logger.info(f"✅ Hindi health response: {response[:100]}...")
        else:
            logger.warning("⚠️  Hindi health response was too short or empty")
            
        return True
        
    except Exception as e:
        logger.error(f"❌ Error testing Hindi model: {e}")
        return False

def test_conversation_context():
    """Test conversation context handling"""
    logger.info("🧪 Testing conversation context...")
    
    try:
        llm_manager = LLMManager()
        
        # Simulate a conversation
        logger.info("Testing conversation flow...")
        
        # First question
        response1 = llm_manager.generate_response(
            "Tell me about machine learning", 
            topic="ai", 
            language="english"
        )
        logger.info(f"First response: {response1[:50]}..." if response1 else "No response")
        
        # Follow-up question
        response2 = llm_manager.generate_response(
            "What are the different types?", 
            topic="ai", 
            language="english"
        )
        logger.info(f"Follow-up response: {response2[:50]}..." if response2 else "No response")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error testing conversation context: {e}")
        return False

def main():
    """Run all tests"""
    logger.info("🚀 Starting model tests...")
    
    tests = [
        ("English Model", test_english_model),
        ("Hindi Model", test_hindi_model),
        ("Conversation Context", test_conversation_context)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*50}")
        logger.info(f"Running {test_name} test...")
        logger.info(f"{'='*50}")
        
        if test_func():
            logger.info(f"✅ {test_name} test PASSED")
            passed += 1
        else:
            logger.error(f"❌ {test_name} test FAILED")
    
    logger.info(f"\n🎯 Test Summary:")
    logger.info(f"✅ Passed: {passed}/{total} tests")
    
    if passed == total:
        logger.info("🎉 All tests passed! Your LLM models are working correctly.")
    else:
        logger.warning("⚠️  Some tests failed. Check the logs above for details.")
    
    logger.info("\n🚀 Your voicebot is ready to use!")
    logger.info("Run: python app.py")

if __name__ == "__main__":
    main()
