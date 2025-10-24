from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import speech_recognition as sr
import pyttsx3
import json
import os
from datetime import datetime
import threading
import time
from ai_agent import AIAgent

app = Flask(__name__)
CORS(app)

# Initialize the AI agent
ai_agent = AIAgent()

# Initialize text-to-speech engine
tts_engine = None
try:
    # Try to fix objc import issue for pyttsx3
    import sys
    import importlib
    
    # Force import objc before pyttsx3
    if 'objc' not in sys.modules:
        import objc
    
    tts_engine = pyttsx3.init()
    tts_engine.setProperty('rate', 150)  # Speed of speech
    tts_engine.setProperty('volume', 0.8)  # Volume level
    print("Text-to-speech engine initialized successfully")
except Exception as e:
    print(f"Warning: Could not initialize text-to-speech engine: {e}")
    print("Text-to-speech functionality will be disabled")
    print("Note: You can still use browser's built-in text-to-speech by clicking 'Speak Response'")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process_voice', methods=['POST'])
def process_voice():
    try:
        # Get audio file from request
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        
        # Process the audio and get response
        response = ai_agent.process_voice_input(audio_file)
        
        return jsonify({
            'success': True,
            'response': response['text'],
            'confidence': response['confidence']
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/process_text', methods=['POST'])
def process_text():
    try:
        data = request.get_json()
        user_query = data.get('text', '')
        
        if not user_query:
            return jsonify({'error': 'No text provided'}), 400
        
        # Process the text query
        response = ai_agent.process_text_input(user_query)
        
        return jsonify({
            'success': True,
            'response': response['text'],
            'confidence': response['confidence']
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/speak', methods=['POST'])
def speak():
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        # Use threading to avoid blocking the web interface
        def speak_text():
            if tts_engine:
                tts_engine.say(text)
                tts_engine.runAndWait()
            else:
                print(f"TTS not available. Text to speak: {text}")
        
        thread = threading.Thread(target=speak_text)
        thread.start()
        
        return jsonify({'success': True})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/get_questions', methods=['GET'])
def get_questions():
    """Get all available questions from the question bank"""
    try:
        questions = ai_agent.get_available_questions()
        return jsonify({'success': True, 'questions': questions})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/get_topics', methods=['GET'])
def get_topics():
    """Get all available topics"""
    try:
        topics = ai_agent.get_available_topics()
        return jsonify({'success': True, 'topics': topics})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/set_topic', methods=['POST'])
def set_topic():
    """Set the current topic"""
    try:
        data = request.get_json()
        topic = data.get('topic', '')
        
        if not topic:
            return jsonify({'error': 'No topic provided'}), 400
        
        success = ai_agent.set_topic(topic)
        
        if success:
            questions = ai_agent.get_available_questions()
            return jsonify({
                'success': True, 
                'topic': topic,
                'questions': questions,
                'topic_name': ai_agent.get_available_topics()[topic]
            })
        else:
            return jsonify({'error': 'Invalid topic'}), 400
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/get_languages', methods=['GET'])
def get_languages():
    """Get all available languages"""
    try:
        languages = ai_agent.get_available_languages()
        return jsonify({'success': True, 'languages': languages})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/set_language', methods=['POST'])
def set_language():
    """Set the current language"""
    try:
        data = request.get_json()
        language = data.get('language', '')
        
        if not language:
            return jsonify({'error': 'No language provided'}), 400
        
        success = ai_agent.set_language(language)
        
        if success:
            questions = ai_agent.get_available_questions()
            return jsonify({
                'success': True, 
                'language': language,
                'language_name': ai_agent.get_available_languages()[language],
                'questions': questions
            })
        else:
            return jsonify({'error': 'Invalid language'}), 400
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/clear_conversation', methods=['POST'])
def clear_conversation():
    """Clear conversation history"""
    try:
        ai_agent.clear_conversation_history()
        return jsonify({'success': True, 'message': 'Conversation history cleared'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/get_conversation_history', methods=['GET'])
def get_conversation_history():
    """Get conversation history"""
    try:
        history = ai_agent.get_conversation_history()
        return jsonify({'success': True, 'history': history})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
