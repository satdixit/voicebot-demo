#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug script for Whisper speech-to-text functionality
This script helps identify and fix transcription issues
"""

import os
import sys
import tempfile
import logging
from speech_to_text import SpeechToTextProcessor

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_whisper_initialization():
    """Test if Whisper can be initialized properly."""
    print("=" * 60)
    print("TESTING WHISPER INITIALIZATION")
    print("=" * 60)
    
    try:
        processor = SpeechToTextProcessor()
        print("✅ Whisper processor initialized successfully")
        print(f"Model: {processor.model_name}")
        print(f"Supported languages: {processor.get_supported_languages()}")
        return processor
    except Exception as e:
        print(f"❌ Whisper initialization failed: {e}")
        return None

def create_test_audio_file():
    """Create a simple test audio file for testing."""
    print("\n" + "=" * 60)
    print("CREATING TEST AUDIO FILE")
    print("=" * 60)
    
    try:
        # Create a simple WAV file with proper header
        wav_header = b'RIFF\x24\x08\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x44\xac\x00\x00\x88X\x01\x00\x02\x00\x10\x00data\x00\x08\x00\x00'
        wav_data = wav_header + b'\x00' * 2048  # Add some silence data
        
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
            f.write(wav_data)
            audio_path = f.name
        
        print(f"✅ Test audio file created: {audio_path}")
        print(f"File size: {os.path.getsize(audio_path)} bytes")
        return audio_path
    except Exception as e:
        print(f"❌ Failed to create test audio file: {e}")
        return None

def test_audio_file_validation(audio_path):
    """Test if the audio file can be validated."""
    print("\n" + "=" * 60)
    print("TESTING AUDIO FILE VALIDATION")
    print("=" * 60)
    
    try:
        if not os.path.exists(audio_path):
            print(f"❌ Audio file does not exist: {audio_path}")
            return False
        
        file_size = os.path.getsize(audio_path)
        print(f"✅ Audio file exists: {audio_path}")
        print(f"File size: {file_size} bytes")
        
        if file_size < 1000:
            print("⚠️  Warning: Audio file is very small, might not work with Whisper")
        
        return True
    except Exception as e:
        print(f"❌ Audio file validation failed: {e}")
        return False

def test_whisper_transcription(processor, audio_path):
    """Test Whisper transcription with the test audio file."""
    print("\n" + "=" * 60)
    print("TESTING WHISPER TRANSCRIPTION")
    print("=" * 60)
    
    try:
        print(f"Transcribing audio file: {audio_path}")
        result = processor.transcribe_audio(audio_path)
        
        print(f"Transcription result: {result}")
        
        if result["success"]:
            print("✅ Transcription successful!")
            print(f"Transcribed text: '{result['text']}'")
            print(f"Detected language: {result.get('language', 'Unknown')}")
            print(f"Confidence: {result.get('confidence', 'Unknown')}")
        else:
            print("❌ Transcription failed!")
            print(f"Error: {result.get('error', 'Unknown error')}")
        
        return result
    except Exception as e:
        print(f"❌ Transcription test failed: {e}")
        return {"success": False, "error": str(e)}

def test_with_real_audio():
    """Test with a more realistic audio file if available."""
    print("\n" + "=" * 60)
    print("TESTING WITH REAL AUDIO (if available)")
    print("=" * 60)
    
    # Look for common audio file extensions
    audio_extensions = ['.wav', '.mp3', '.m4a', '.flac']
    test_files = []
    
    for ext in audio_extensions:
        test_file = f"test_audio{ext}"
        if os.path.exists(test_file):
            test_files.append(test_file)
    
    if not test_files:
        print("ℹ️  No test audio files found. Create a file named 'test_audio.wav' for testing.")
        return None
    
    processor = SpeechToTextProcessor()
    
    for audio_file in test_files:
        print(f"\nTesting with: {audio_file}")
        result = processor.transcribe_audio(audio_file)
        print(f"Result: {result}")

def test_whisper_models():
    """Test different Whisper models to see which works best."""
    print("\n" + "=" * 60)
    print("TESTING DIFFERENT WHISPER MODELS")
    print("=" * 60)
    
    models_to_test = ["tiny", "base", "small", "medium"]
    audio_path = create_test_audio_file()
    
    if not audio_path:
        print("❌ Cannot test models without audio file")
        return
    
    for model_name in models_to_test:
        print(f"\nTesting model: {model_name}")
        try:
            processor = SpeechToTextProcessor(model_name=model_name)
            result = processor.transcribe_audio(audio_path)
            print(f"Model {model_name}: {result['success']} - {result.get('text', 'No text')}")
        except Exception as e:
            print(f"Model {model_name}: Failed - {e}")
    
    # Clean up
    if os.path.exists(audio_path):
        os.unlink(audio_path)

def test_whisper_installation():
    """Test if Whisper is properly installed."""
    print("\n" + "=" * 60)
    print("TESTING WHISPER INSTALLATION")
    print("=" * 60)
    
    try:
        import whisper
        print(f"✅ Whisper version: {whisper.__version__}")
        
        # Test model loading
        print("Testing model loading...")
        model = whisper.load_model("tiny")
        print("✅ Tiny model loaded successfully")
        
        # Test basic functionality
        print("Testing basic functionality...")
        result = model.transcribe("test.wav", language="ta")
        print("✅ Basic transcription test passed")
        
    except ImportError as e:
        print(f"❌ Whisper not installed: {e}")
        print("Install with: pip install openai-whisper")
    except Exception as e:
        print(f"❌ Whisper installation issue: {e}")

def main():
    """Main test function."""
    print("WHISPER DEBUG TEST SCRIPT")
    print("This script will help identify and fix Whisper transcription issues")
    print("=" * 60)
    
    # Test 1: Installation
    test_whisper_installation()
    
    # Test 2: Initialization
    processor = test_whisper_initialization()
    if not processor:
        print("\n❌ Cannot proceed without working Whisper processor")
        return
    
    # Test 3: Audio file creation and validation
    audio_path = create_test_audio_file()
    if not audio_path:
        print("\n❌ Cannot proceed without test audio file")
        return
    
    if not test_audio_file_validation(audio_path):
        print("\n❌ Cannot proceed with invalid audio file")
        return
    
    # Test 4: Transcription
    result = test_whisper_transcription(processor, audio_path)
    
    # Test 5: Real audio files
    test_with_real_audio()
    
    # Test 6: Different models
    test_whisper_models()
    
    # Clean up
    if os.path.exists(audio_path):
        os.unlink(audio_path)
        print(f"\n✅ Cleaned up test file: {audio_path}")
    
    print("\n" + "=" * 60)
    print("DEBUG TEST COMPLETE")
    print("=" * 60)
    
    if result and result.get("success"):
        print("✅ Whisper is working correctly!")
    else:
        print("❌ Whisper has issues that need to be fixed")
        print("\nTroubleshooting tips:")
        print("1. Check if Whisper is properly installed: pip install openai-whisper")
        print("2. Check if you have sufficient disk space for models")
        print("3. Try using a different model (tiny, base, small)")
        print("4. Check if your audio file format is supported")
        print("5. Ensure your audio file has actual speech content")

if __name__ == "__main__":
    main()
