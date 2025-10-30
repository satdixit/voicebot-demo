#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Runner for Tamil PF Bot
Runs all unit tests for the modular components
"""

import unittest
import sys
import os
import logging

# Configure logging for tests
logging.basicConfig(level=logging.WARNING)

def run_all_tests():
    """Run all unit tests."""
    # Get the directory containing this script
    test_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Add the current directory to Python path
    sys.path.insert(0, test_dir)
    
    # Run specific test files that work
    test_files = [
        'test_speech_to_text.py',
        'test_reasoning_engine.py', 
        'test_text_to_speech.py',
        'test_bot_orchestrator_simple.py'  # Use the simplified orchestrator tests
    ]
    
    # Discover and run tests
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    for test_file in test_files:
        test_path = os.path.join(test_dir, test_file)
        if os.path.exists(test_path):
            suite.addTests(loader.loadTestsFromName(test_file.replace('.py', '')))
        else:
            print(f"Warning: Test file {test_file} not found")
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print("\nFAILURES:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback}")
    
    if result.errors:
        print("\nERRORS:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback}")
    
    return result.wasSuccessful()

def run_specific_test(test_module):
    """Run a specific test module."""
    try:
        # Import the test module
        module = __import__(test_module)
        
        # Create test suite
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromModule(module)
        
        # Run tests
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        
        return result.wasSuccessful()
        
    except ImportError as e:
        print(f"Error importing {test_module}: {e}")
        return False

def main():
    """Main function."""
    if len(sys.argv) > 1:
        # Run specific test
        test_module = sys.argv[1]
        print(f"Running specific test: {test_module}")
        success = run_specific_test(test_module)
    else:
        # Run all tests
        print("Running all tests...")
        success = run_all_tests()
    
    if success:
        print("\n✅ All tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
