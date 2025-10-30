#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for Tamil PF Bot dependencies
Run this script to verify all dependencies are properly installed
"""

import sys
import importlib

def test_import(module_name, package_name=None):
    """Test if a module can be imported."""
    try:
        if package_name:
            importlib.import_module(package_name)
        else:
            importlib.import_module(module_name)
        print(f"✓ {module_name} - OK")
        return True
    except ImportError as e:
        print(f"✗ {module_name} - FAILED: {e}")
        return False

def test_ollama():
    """Test Ollama connection and models."""
    try:
        import ollama
        models_response = ollama.list()
        available_models = [model.model for model in models_response.models]
        
        if available_models:
            print(f"✓ Ollama - OK (Available models: {', '.join(available_models)})")
            return True
        else:
            print("✗ Ollama - No models available. Run: ollama pull mistral")
            return False
    except Exception as e:
        print(f"✗ Ollama - FAILED: {e}")
        print("  Please ensure Ollama is installed and running")
        return False

def test_whisper():
    """Test Whisper model loading."""
    try:
        import whisper
        print("✓ Whisper - Testing model loading...")
        model = whisper.load_model("base")
        print("✓ Whisper - Model loaded successfully")
        return True
    except Exception as e:
        print(f"✗ Whisper - FAILED: {e}")
        return False

def main():
    """Run all dependency tests."""
    print("Tamil PF Bot - Dependency Test")
    print("=" * 40)
    
    tests_passed = 0
    total_tests = 0
    
    # Test basic imports
    dependencies = [
        ("gradio", None),
        ("whisper", None),
        ("gtts", None),
        ("playsound", None),
        ("ollama", None),
        ("json", None),
        ("os", None),
        ("tempfile", None),
        ("datetime", None),
        ("logging", None),
    ]
    
    print("\nTesting basic dependencies:")
    for module, package in dependencies:
        total_tests += 1
        if test_import(module, package):
            tests_passed += 1
    
    # Test Ollama connection
    print("\nTesting Ollama connection:")
    total_tests += 1
    if test_ollama():
        tests_passed += 1
    
    # Test Whisper model loading
    print("\nTesting Whisper model:")
    total_tests += 1
    if test_whisper():
        tests_passed += 1
    
    # Summary
    print("\n" + "=" * 40)
    print(f"Test Results: {tests_passed}/{total_tests} passed")
    
    if tests_passed == total_tests:
        print("✓ All tests passed! You can run the Tamil PF Bot.")
        print("\nTo start the bot, run:")
        print("python tamil_pf_bot.py")
    else:
        print("✗ Some tests failed. Please install missing dependencies:")
        print("pip install -r requirements.txt")
        print("\nFor Ollama issues, visit: https://ollama.ai/")

if __name__ == "__main__":
    main()
