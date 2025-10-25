import speech_recognition as sr
import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from llm_manager import LLMManager
from conversation_manager import ConversationManager

class AIAgent:
    def __init__(self):
        self.question_banks_dir = 'question_banks'
        self.current_topic = 'ai'  # Default topic
        self.current_language = 'english'  # Default language
        self.question_bank_file = 'question_banks/ai.json'
        self.question_bank = self.load_question_bank()
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        self.recognizer = sr.Recognizer()
        
        # Initialize LLM Manager
        self.llm_manager = LLMManager()
        
        # Initialize Conversation Manager
        self.conversation_manager = ConversationManager()
        
        # Train the vectorizer on questions
        if self.question_bank:
            self.train_vectorizer()
    
    def load_question_bank(self):
        """Load question bank from JSON file"""
        if os.path.exists(self.question_bank_file):
            try:
                with open(self.question_bank_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading question bank: {e}")
                return self.create_sample_question_bank()
        else:
            return self.create_sample_question_bank()
    
    def create_sample_question_bank(self):
        """Create a sample question bank if none exists"""
        sample_qa = [
            {
                "question": "What is artificial intelligence?",
                "answer": "Artificial Intelligence (AI) is a branch of computer science that aims to create machines capable of intelligent behavior, including learning, reasoning, and problem-solving."
            },
            {
                "question": "How does machine learning work?",
                "answer": "Machine learning is a subset of AI that enables computers to learn and improve from experience without being explicitly programmed. It uses algorithms to find patterns in data and make predictions."
            },
            {
                "question": "What is the difference between supervised and unsupervised learning?",
                "answer": "Supervised learning uses labeled training data to learn a mapping from inputs to outputs, while unsupervised learning finds hidden patterns in data without labeled examples."
            },
            {
                "question": "What is natural language processing?",
                "answer": "Natural Language Processing (NLP) is a field of AI that focuses on enabling computers to understand, interpret, and generate human language in a valuable way."
            },
            {
                "question": "What are neural networks?",
                "answer": "Neural networks are computing systems inspired by biological neural networks. They consist of interconnected nodes (neurons) that process information and can learn to recognize patterns."
            },
            {
                "question": "What is deep learning?",
                "answer": "Deep learning is a subset of machine learning that uses neural networks with multiple layers (deep neural networks) to model and understand complex patterns in data."
            },
            {
                "question": "What is computer vision?",
                "answer": "Computer vision is a field of AI that enables computers to interpret and understand visual information from the world, including images and videos."
            },
            {
                "question": "What is the difference between AI and machine learning?",
                "answer": "AI is the broader concept of machines being able to carry out tasks in a smart way, while machine learning is a specific application of AI where machines access data and learn for themselves."
            },
            {
                "question": "What are the main types of AI?",
                "answer": "The main types of AI are: Narrow AI (designed for specific tasks), General AI (human-level intelligence), and Super AI (exceeds human intelligence)."
            },
            {
                "question": "What is reinforcement learning?",
                "answer": "Reinforcement learning is a type of machine learning where an agent learns to make decisions by taking actions in an environment to maximize cumulative reward."
            }
        ]
        
        # Save the sample question bank
        with open(self.question_bank_file, 'w', encoding='utf-8') as f:
            json.dump(sample_qa, f, indent=2, ensure_ascii=False)
        
        return sample_qa
    
    def train_vectorizer(self):
        """Train the TF-IDF vectorizer on the question bank"""
        questions = [qa['question'] for qa in self.question_bank]
        self.question_vectors = self.vectorizer.fit_transform(questions)
    
    def find_best_match(self, user_query, threshold=0.3):
        """Find the best matching question using TF-IDF and cosine similarity"""
        if not self.question_bank:
            return None, 0
        
        # Vectorize the user query
        query_vector = self.vectorizer.transform([user_query])
        
        # Calculate cosine similarity
        similarities = cosine_similarity(query_vector, self.question_vectors)[0]
        
        # Find the best match
        best_match_idx = np.argmax(similarities)
        best_similarity = similarities[best_match_idx]
        
        if best_similarity >= threshold:
            return self.question_bank[best_match_idx], best_similarity
        
        return None, best_similarity
    
    def process_text_input(self, user_query):
        """Process text input and return appropriate response"""
        user_query = user_query.strip()
        
        # Check if it's a pleasantry first
        pleasantry_type = self.conversation_manager.is_pleasantry(user_query, self.current_language)
        if pleasantry_type:
            response_text = self.conversation_manager.get_pleasantry_response(pleasantry_type, self.current_language)
            self.conversation_manager.add_to_history(user_query, response_text, 1.0, 'pleasantry')
            return {
                'text': response_text,
                'confidence': 1.0,
                'matched_question': None,
                'source': 'pleasantry'
            }
        
        # Try LLM first for dynamic responses with conversation context
        try:
            # Get full conversation history for context
            conversation_history = self.conversation_manager.get_recent_context(10)  # Get last 10 interactions
            
            if conversation_history:
                # Build context from conversation history
                context_prompt = self.conversation_manager.build_full_context_prompt(
                    user_query, conversation_history, self.current_language, self.current_topic
                )
                enhanced_query = context_prompt
            else:
                enhanced_query = user_query
            
            llm_response = self.llm_manager.generate_response(
                enhanced_query, 
                self.current_topic, 
                self.current_language
            )
            
            if llm_response and len(llm_response.strip()) > 10:
                self.conversation_manager.add_to_history(user_query, llm_response, 0.9, 'llm')
                return {
                    'text': llm_response,
                    'confidence': 0.9,
                    'matched_question': None,
                    'source': 'llm'
                }
        except Exception as e:
            print(f"LLM generation failed: {e}")
            # Continue to question bank matching if LLM fails
        
        # Fallback to question bank matching
        user_query_lower = user_query.lower()
        best_match, confidence = self.find_best_match(user_query_lower)
        
        # Apply 80% confidence threshold
        if best_match and self.conversation_manager.should_use_confidence_threshold(confidence, 0.8):
            self.conversation_manager.add_to_history(user_query, best_match['answer'], float(confidence), 'question_bank')
            return {
                'text': best_match['answer'],
                'confidence': float(confidence),
                'matched_question': best_match['question'],
                'source': 'question_bank'
            }
        else:
            # Use conversation manager's low confidence response
            response_text = self.conversation_manager.get_low_confidence_response(self.current_language)
            self.conversation_manager.add_to_history(user_query, response_text, float(confidence) if confidence else 0.0, 'low_confidence')
            return {
                'text': response_text,
                'confidence': float(confidence) if confidence else 0.0,
                'matched_question': None,
                'source': 'low_confidence'
            }
    
    def process_voice_input(self, audio_file):
        """Process voice input and return appropriate response"""
        try:
            # Get the original filename and extension
            original_filename = audio_file.filename or 'audio'
            
            # Determine file extension and create appropriate temp file
            if original_filename.endswith('.webm'):
                temp_audio_path = 'temp_audio.webm'
            elif original_filename.endswith('.mp4'):
                temp_audio_path = 'temp_audio.mp4'
            else:
                temp_audio_path = 'temp_audio.wav'
            
            # Save the uploaded audio file temporarily
            audio_file.save(temp_audio_path)
            
            # Convert speech to text
            with sr.AudioFile(temp_audio_path) as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.record(source)
                
                # Set language for speech recognition based on current language
                if self.current_language == 'hindi':
                    user_query = self.recognizer.recognize_google(audio, language='hi-IN')
                else:
                    user_query = self.recognizer.recognize_google(audio, language='en-US')
            
            # Clean up temporary file
            if os.path.exists(temp_audio_path):
                os.remove(temp_audio_path)
            
            # Process the text query
            return self.process_text_input(user_query)
        
        except sr.UnknownValueError:
            # Language-specific error messages
            if self.current_language == 'hindi':
                error_msg = "क्षमा करें, मैं आपकी आवाज़ नहीं समझ सका। कृपया स्पष्ट रूप से बोलने का प्रयास करें।"
            else:
                error_msg = "Sorry, I couldn't understand your speech. Please try speaking more clearly."
            
            return {
                'text': error_msg,
                'confidence': 0.0,
                'matched_question': None
            }
        except sr.RequestError as e:
            # Language-specific error messages
            if self.current_language == 'hindi':
                error_msg = f"क्षमा करें, स्पीच रिकग्निशन सेवा में त्रुटि हुई: {str(e)}"
            else:
                error_msg = f"Sorry, there was an error with the speech recognition service: {str(e)}"
            
            return {
                'text': error_msg,
                'confidence': 0.0,
                'matched_question': None
            }
        except Exception as e:
            # Language-specific error messages
            if self.current_language == 'hindi':
                error_msg = f"क्षमा करें, आपके वॉइस इनपुट को प्रोसेस करने में त्रुटि हुई: {str(e)}"
            else:
                error_msg = f"Sorry, there was an error processing your voice input: {str(e)}"
            
            return {
                'text': error_msg,
                'confidence': 0.0,
                'matched_question': None
            }
    
    def get_available_questions(self):
        """Get all available questions from the question bank"""
        return [qa['question'] for qa in self.question_bank]
    
    def get_available_topics(self):
        """Get list of available topics"""
        topics = {
            'ai': 'Learn about AI',
            'cooking': 'Learn Cooking',
            'health': 'Health & Wellness'
        }
        return topics
    
    def set_topic(self, topic):
        """Set the current topic and load appropriate question bank"""
        if topic in self.get_available_topics():
            self.current_topic = topic
            # Clear conversation history when topic changes
            self.conversation_manager.clear_history()
            return self.load_question_bank_for_topic(topic)
        return False
    
    def set_language(self, language):
        """Set the current language and reload question bank"""
        if language in self.get_available_languages():
            self.current_language = language
            # Clear conversation history when language changes
            self.conversation_manager.clear_history()
            # Reload question bank for current topic with new language
            return self.load_question_bank_for_topic(self.current_topic)
        return False
    
    def get_available_languages(self):
        """Get available languages"""
        return self.llm_manager.get_available_languages()
    
    def clear_conversation_history(self):
        """Clear conversation history"""
        self.conversation_manager.clear_history()
    
    def get_conversation_history(self):
        """Get conversation history"""
        return self.conversation_manager.get_recent_context()
    
    def load_question_bank_for_topic(self, topic):
        """Load question bank for specific topic and language"""
        topic_files = {
            'ai': {
                'english': 'question_banks/ai.json',
                'hindi': 'question_banks/ai_hindi.json'
            },
            'cooking': {
                'english': 'question_banks/cooking.json',
                'hindi': 'question_banks/cooking_hindi.json'
            },
            'health': {
                'english': 'question_banks/health.json',
                'hindi': 'question_banks/health_hindi.json'
            }
        }
        
        if topic in topic_files and self.current_language in topic_files[topic]:
            self.question_bank_file = topic_files[topic][self.current_language]
            self.question_bank = self.load_question_bank()
            if self.question_bank:
                # Update stop words based on language
                if self.current_language == 'hindi':
                    self.vectorizer = TfidfVectorizer(stop_words=None, max_features=1000)
                else:
                    self.vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
                self.train_vectorizer()
                return True
        return False
    
    def add_question_answer(self, question, answer):
        """Add a new question-answer pair to the question bank"""
        new_qa = {
            "question": question,
            "answer": answer
        }
        self.question_bank.append(new_qa)
        
        # Save updated question bank
        with open(self.question_bank_file, 'w', encoding='utf-8') as f:
            json.dump(self.question_bank, f, indent=2, ensure_ascii=False)
        
        # Retrain vectorizer
        self.train_vectorizer()
        
        return True
