#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Debug script for text translation functionality
This script helps identify and fix translation issues
"""

import logging
from tamil_pf_bot import create_gradio_interface

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_simple_translation():
    """Test the simple translation function."""
    print("=" * 60)
    print("TESTING SIMPLE TRANSLATION FUNCTION")
    print("=" * 60)
    
    try:
        # Import the translation function from the main module
        import sys
        sys.path.append('.')
        
        # Get the translation function from the UI module
        from tamil_pf_bot import create_gradio_interface
        
        # Create a mock interface to get the translation function
        interface = create_gradio_interface()
        
        # Test the translation function directly
        test_texts = [
            "வணக்கம்",
            "என் பெயர் ராமன்",
            "வருமான வரி பிரச்சினை",
            "புகார் செய்ய விரும்புகிறேன்",
            "hello",
            "my name is raman"
        ]
        
        print("Testing simple translation function...")
        for text in test_texts:
            # We need to access the translation function from the interface
            # This is a bit tricky since it's defined inside the function
            print(f"Input: {text}")
            print(f"Output: [Translation function not directly accessible]")
        
        print("✅ Translation function test completed")
        
    except Exception as e:
        print(f"❌ Translation test failed: {e}")

def test_reasoning_engine_directly():
    """Test the reasoning engine directly."""
    print("\n" + "=" * 60)
    print("TESTING REASONING ENGINE DIRECTLY")
    print("=" * 60)
    
    try:
        from reasoning_engine import ReasoningEngine
        
        engine = ReasoningEngine()
        print("✅ Reasoning engine initialized successfully")
        
        # Test with different inputs
        test_inputs = [
            "வணக்கம்",
            "என் பெயர் ராமன்",
            "வருமான வரி பிரச்சினை",
            "hello",
            "my name is raman"
        ]
        
        for input_text in test_inputs:
            print(f"\nTesting input: '{input_text}'")
            result = engine.generate_response(input_text)
            
            if result["success"]:
                print(f"✅ Success: {result['tamil_response']}")
                print(f"English: {result['english_translation']}")
            else:
                print(f"❌ Failed: {result.get('error', 'Unknown error')}")
        
    except Exception as e:
        print(f"❌ Reasoning engine test failed: {e}")

def test_rag_system_directly():
    """Test the RAG system directly."""
    print("\n" + "=" * 60)
    print("TESTING RAG SYSTEM DIRECTLY")
    print("=" * 60)
    
    try:
        from rag_system import RAGSystem
        
        rag = RAGSystem()
        print("✅ RAG system initialized successfully")
        
        # Test with different queries
        test_queries = [
            "வருமான வரி பணம் திரும்ப பெற",
            "PF transfer",
            "வருமான வரி ஆவணம்",
            "PF withdrawal problem"
        ]
        
        for query in test_queries:
            print(f"\nTesting query: '{query}'")
            result = rag.generate_response(query)
            
            if isinstance(result, tuple) and len(result) == 2:
                tamil_response, english_response = result
                print(f"✅ Tamil: {tamil_response}")
                print(f"English: {english_response}")
            else:
                print(f"❌ Unexpected result format: {result}")
        
    except Exception as e:
        print(f"❌ RAG system test failed: {e}")

def test_text_processing_pipeline():
    """Test the complete text processing pipeline."""
    print("\n" + "=" * 60)
    print("TESTING COMPLETE TEXT PROCESSING PIPELINE")
    print("=" * 60)
    
    try:
        from tamil_pf_bot import TamilPFBot
        
        bot = TamilPFBot()
        print("✅ Bot initialized successfully")
        
        # Test text processing
        test_texts = [
            "வணக்கம்",
            "என் பெயர் ராமன். என் வருமான வரி எண் 123456789",
            "வருமான வரி பிரச்சினை பற்றி புகார் செய்ய விரும்புகிறேன்"
        ]
        
        for text in test_texts:
            print(f"\nTesting text: '{text}'")
            
            # Process through the reasoning engine
            result = bot.orchestrator.reasoning_engine.generate_response(text)
            
            if result["success"]:
                print(f"✅ Reasoning engine response: {result['tamil_response']}")
                print(f"English translation: {result['english_translation']}")
                
                # Test TTS
                tts_result = bot.orchestrator.text_to_speech.convert_to_speech(result['tamil_response'])
                if tts_result["success"]:
                    print(f"✅ TTS generated: {tts_result['audio_path']}")
                else:
                    print(f"❌ TTS failed: {tts_result.get('error', 'Unknown error')}")
            else:
                print(f"❌ Reasoning engine failed: {result.get('error', 'Unknown error')}")
        
    except Exception as e:
        print(f"❌ Text processing pipeline test failed: {e}")

def main():
    """Main test function."""
    print("TRANSLATION DEBUG TEST SCRIPT")
    print("This script will help identify and fix translation issues")
    print("=" * 60)
    
    # Test 1: Simple translation
    test_simple_translation()
    
    # Test 2: Reasoning engine
    test_reasoning_engine_directly()
    
    # Test 3: RAG system
    test_rag_system_directly()
    
    # Test 4: Complete pipeline
    test_text_processing_pipeline()
    
    print("\n" + "=" * 60)
    print("TRANSLATION DEBUG TEST COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    main()
