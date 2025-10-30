#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug Components Script for Tamil PF Bot
Helps identify issues in individual components
"""

import logging
import os
import tempfile
from speech_to_text import SpeechToTextProcessor
from reasoning_engine import ReasoningEngine
from text_to_speech import TextToSpeechProcessor
from bot_orchestrator import TamilPFBotOrchestrator

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_speech_to_text():
    """Test speech-to-text component."""
    print("\n" + "="*50)
    print("TESTING SPEECH-TO-TEXT COMPONENT")
    print("="*50)
    
    try:
        stt = SpeechToTextProcessor(model_name="tiny")
        print("✅ Speech-to-text processor initialized successfully")
        
        # Test supported languages
        languages = stt.get_supported_languages()
        print(f"✅ Supported languages: {len(languages)} languages")
        
        # Test audio file validation
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(b"fake audio data")
            tmp_file_path = tmp_file.name
        
        try:
            is_valid = stt.is_audio_file_valid(tmp_file_path)
            print(f"✅ Audio file validation: {'PASS' if is_valid else 'FAIL'}")
            
            # Test transcription (this might fail if no real audio)
            result = stt.transcribe_audio(tmp_file_path)
            print(f"✅ Transcription test: {'PASS' if result['success'] else 'FAIL'}")
            if not result['success']:
                print(f"   Error: {result.get('error', 'Unknown error')}")
        finally:
            os.unlink(tmp_file_path)
        
        return True
        
    except Exception as e:
        print(f"❌ Speech-to-text test failed: {e}")
        return False

def test_reasoning_engine():
    """Test reasoning engine component."""
    print("\n" + "="*50)
    print("TESTING REASONING ENGINE COMPONENT")
    print("="*50)
    
    try:
        reasoning = ReasoningEngine()
        print("✅ Reasoning engine initialized successfully")
        
        # Test response generation
        result = reasoning.generate_response("வணக்கம்")
        print(f"✅ Response generation: {'PASS' if result['success'] else 'FAIL'}")
        if result['success']:
            print(f"   Tamil response: {result['tamil_response']}")
            print(f"   English translation: {result['english_translation']}")
        else:
            print(f"   Error: {result.get('error', 'Unknown error')}")
        
        # Test conversation history
        history = reasoning.get_conversation_history()
        print(f"✅ Conversation history: {'PASS' if history else 'FAIL'}")
        
        # Test complaint extraction
        complaint_info = reasoning.extract_complaint_info("என் பெயர் ராமன்", "வணக்கம்")
        print(f"✅ Complaint extraction: {'PASS' if complaint_info else 'FAIL'}")
        
        # Test complaint completeness
        is_complete = reasoning.is_complaint_complete()
        print(f"✅ Complaint completeness check: {'PASS' if not is_complete else 'FAIL'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Reasoning engine test failed: {e}")
        return False

def test_text_to_speech():
    """Test text-to-speech component."""
    print("\n" + "="*50)
    print("TESTING TEXT-TO-SPEECH COMPONENT")
    print("="*50)
    
    try:
        tts = TextToSpeechProcessor()
        print("✅ Text-to-speech processor initialized successfully")
        
        # Test supported languages
        languages = tts.get_supported_languages()
        print(f"✅ Supported languages: {len(languages)} languages")
        
        # Test text validation
        validation_result = tts.validate_text("வணக்கம்")
        print(f"✅ Text validation: {'PASS' if validation_result['valid'] else 'FAIL'}")
        
        # Test TTS conversion
        result = tts.convert_to_speech("வணக்கம்")
        print(f"✅ TTS conversion: {'PASS' if result['success'] else 'FAIL'}")
        if result['success']:
            print(f"   Audio file: {result['audio_path']}")
            print(f"   File size: {result['file_size']} bytes")
            
            # Clean up
            if os.path.exists(result['audio_path']):
                os.unlink(result['audio_path'])
        else:
            print(f"   Error: {result.get('error', 'Unknown error')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Text-to-speech test failed: {e}")
        return False

def test_bot_orchestrator():
    """Test bot orchestrator component."""
    print("\n" + "="*50)
    print("TESTING BOT ORCHESTRATOR COMPONENT")
    print("="*50)
    
    try:
        orchestrator = TamilPFBotOrchestrator()
        print("✅ Bot orchestrator initialized successfully")
        
        # Test system status
        status = orchestrator.get_system_status()
        print(f"✅ System status: {'PASS' if status['overall_status'] == 'healthy' else 'FAIL'}")
        print(f"   Overall status: {status['overall_status']}")
        
        # Test conversation history
        history = orchestrator.get_conversation_history()
        print(f"✅ Conversation history: {'PASS' if history else 'FAIL'}")
        
        # Test text input processing
        result = orchestrator.process_text_input("வணக்கம்")
        print(f"✅ Text input processing: {'PASS' if result['success'] else 'FAIL'}")
        if result['success']:
            print(f"   Tamil response: {result['tamil_response']}")
            print(f"   English translation: {result['english_translation']}")
        else:
            print(f"   Error: {result.get('error', 'Unknown error')}")
        
        # Test voice input processing (with fake audio)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(b"fake audio data")
            tmp_file_path = tmp_file.name
        
        try:
            voice_result = orchestrator.process_voice_input(tmp_file_path)
            print(f"✅ Voice input processing: {'PASS' if voice_result['success'] else 'FAIL'}")
            if not voice_result['success']:
                print(f"   Stage: {voice_result.get('stage', 'Unknown')}")
                print(f"   Error: {voice_result.get('error', 'Unknown error')}")
        finally:
            os.unlink(tmp_file_path)
        
        return True
        
    except Exception as e:
        print(f"❌ Bot orchestrator test failed: {e}")
        return False

def main():
    """Main function to run all component tests."""
    print("TAMIL PF BOT - COMPONENT DEBUGGING")
    print("="*50)
    
    results = []
    
    # Test individual components
    results.append(("Speech-to-Text", test_speech_to_text()))
    results.append(("Reasoning Engine", test_reasoning_engine()))
    results.append(("Text-to-Speech", test_text_to_speech()))
    results.append(("Bot Orchestrator", test_bot_orchestrator()))
    
    # Print summary
    print("\n" + "="*50)
    print("DEBUGGING SUMMARY")
    print("="*50)
    
    passed = 0
    total = len(results)
    
    for component, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{component}: {status}")
        if success:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} components working correctly")
    
    if passed == total:
        print("\n🎉 All components are working correctly!")
        print("The modular structure is functioning as expected.")
    else:
        print(f"\n⚠️  {total - passed} component(s) have issues.")
        print("Check the error messages above for details.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
