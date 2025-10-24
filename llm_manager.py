import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import logging
from typing import Dict, Optional
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMManager:
    def __init__(self):
        self.models = {}
        self.tokenizers = {}
        self.pipelines = {}
        
        # Model configurations for different topics and languages
        self.model_configs = {
            'ai': {
                'english': {
                    'model_name': None,  # Disable LLM for English temporarily to avoid network issues
                    'model_type': 'generation',
                    'max_length': 100,
                    'temperature': 0.7
                },
                'hindi': {
                    'model_name': None,  # Disable LLM for Hindi, use question bank only
                    'model_type': 'generation',
                    'max_length': 100,
                    'temperature': 0.7
                }
            },
            'cooking': {
                'english': {
                    'model_name': None,  # Disable LLM for English temporarily to avoid network issues
                    'model_type': 'generation',
                    'max_length': 100,
                    'temperature': 0.6
                },
                'hindi': {
                    'model_name': None,  # Disable LLM for Hindi, use question bank only
                    'model_type': 'generation',
                    'max_length': 100,
                    'temperature': 0.6
                }
            },
            'health': {
                'english': {
                    'model_name': None,  # Disable LLM for English temporarily to avoid network issues
                    'model_type': 'generation',
                    'max_length': 100,
                    'temperature': 0.5
                },
                'hindi': {
                    'model_name': None,  # Disable LLM for Hindi, use question bank only
                    'model_type': 'generation',
                    'max_length': 100,
                    'temperature': 0.5
                }
            }
        }
        
        # Fallback models for when specific models aren't available
        self.fallback_models = {
            'english': {
                'model_name': None,  # Disable LLM for English temporarily to avoid network issues
                'model_type': 'generation',
                'max_length': 100,
                'temperature': 0.7
            },
            'hindi': {
                'model_name': None,  # Disable LLM for Hindi fallback too
                'model_type': 'generation',
                'max_length': 80,
                'temperature': 0.7
            }
        }
        
        self.current_topic = 'ai'
        self.current_language = 'english'
        
    def get_model_config(self, topic: str, language: str) -> Dict:
        """Get model configuration for topic and language"""
        try:
            return self.model_configs.get(topic, {}).get(language, 
                   self.fallback_models.get(language, self.fallback_models['english']))
        except Exception as e:
            logger.error(f"Error getting model config: {e}")
            return self.fallback_models['english']
    
    def load_model(self, topic: str, language: str) -> bool:
        """Load model for specific topic and language"""
        try:
            model_key = f"{topic}_{language}"
            
            if model_key in self.models:
                return True
                
            config = self.get_model_config(topic, language)
            model_name = config['model_name']
            
            # Skip loading if model_name is None (disabled)
            if model_name is None:
                logger.info(f"LLM disabled for topic: {topic}, language: {language}")
                self.current_topic = topic
                self.current_language = language
                return True
            
            logger.info(f"Loading model: {model_name} for topic: {topic}, language: {language}")
            
            # Load tokenizer
            self.tokenizers[model_key] = AutoTokenizer.from_pretrained(
                model_name,
                padding_side='left'
            )
            
            # Add padding token if not exists
            if self.tokenizers[model_key].pad_token is None:
                self.tokenizers[model_key].pad_token = self.tokenizers[model_key].eos_token
            
            # Load model
            self.models[model_key] = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None
            )
            
            # Create pipeline
            self.pipelines[model_key] = pipeline(
                'text-generation',
                model=self.models[model_key],
                tokenizer=self.tokenizers[model_key],
                device=0 if torch.cuda.is_available() else -1
            )
            
            self.current_topic = topic
            self.current_language = language
            
            logger.info(f"Successfully loaded model: {model_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def generate_response(self, question: str, topic: str = None, language: str = None) -> str:
        """Generate response using LLM"""
        try:
            # Use current topic/language if not specified
            topic = topic or self.current_topic
            language = language or self.current_language
            
            config = self.get_model_config(topic, language)
            
            # If model is disabled (None), return None to use question bank
            if config['model_name'] is None:
                logger.info(f"LLM disabled for {topic}_{language}, using question bank")
                return None
            
            model_key = f"{topic}_{language}"
            
            # Load model if not already loaded
            if model_key not in self.models:
                if not self.load_model(topic, language):
                    return self.get_fallback_response(question, language)
            
            # Create context based on topic
            context = self.get_context_for_topic(topic, language)
            
            # Prepare input
            if config['model_type'] == 'dialogue':
                input_text = f"{context}\nHuman: {question}\nAssistant:"
            else:
                input_text = f"{context}\nप्रश्न: {question}\nउत्तर:" if language == 'hindi' else f"{context}\nQuestion: {question}\nAnswer:"
            
            # Generate response
            response = self.pipelines[model_key](
                input_text,
                max_length=len(input_text.split()) + config['max_length'],
                temperature=config['temperature'],
                do_sample=True,
                pad_token_id=self.tokenizers[model_key].eos_token_id,
                num_return_sequences=1
            )
            
            # Extract generated text
            generated_text = response[0]['generated_text']
            
            # Extract only the assistant's response
            if config['model_type'] == 'dialogue':
                if "Assistant:" in generated_text:
                    assistant_response = generated_text.split("Assistant:")[-1].strip()
                else:
                    assistant_response = generated_text.split(input_text)[-1].strip()
            else:
                if language == 'hindi':
                    if "उत्तर:" in generated_text:
                        assistant_response = generated_text.split("उत्तर:")[-1].strip()
                    else:
                        assistant_response = generated_text.split(input_text)[-1].strip()
                else:
                    if "Answer:" in generated_text:
                        assistant_response = generated_text.split("Answer:")[-1].strip()
                    else:
                        assistant_response = generated_text.split(input_text)[-1].strip()
            
            # Clean up response
            assistant_response = self.clean_response(assistant_response)
            
            return assistant_response if assistant_response else self.get_fallback_response(question, language)
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return self.get_fallback_response(question, language)
    
    def get_context_for_topic(self, topic: str, language: str) -> str:
        """Get context prompt for specific topic and language"""
        contexts = {
            'ai': {
                'english': "You are a friendly AI expert assistant having a natural conversation. Provide helpful, accurate information about artificial intelligence, machine learning, and related technologies. Be conversational, ask follow-up questions when appropriate, and maintain context from previous interactions.",
                'hindi': "आप एक मित्रवत AI विशेषज्ञ सहायक हैं जो प्राकृतिक बातचीत कर रहे हैं। कृत्रिम बुद्धिमत्ता, मशीन लर्निंग और संबंधित तकनीकों के बारे में मददगार, सटीक जानकारी प्रदान करें। बातचीत की शैली में रहें, उचित समय पर अनुवर्ती प्रश्न पूछें, और पिछली बातचीत का संदर्भ बनाए रखें।"
            },
            'cooking': {
                'english': "You are a friendly cooking expert assistant having a natural conversation. Provide helpful cooking tips, recipes, and kitchen advice. Be conversational, ask follow-up questions about preferences, and maintain context from previous cooking discussions.",
                'hindi': "आप एक मित्रवत खाना पकाने के विशेषज्ञ सहायक हैं जो प्राकृतिक बातचीत कर रहे हैं। मददगार खाना पकाने के सुझाव, व्यंजन और रसोई की सलाह प्रदान करें। बातचीत की शैली में रहें, पसंद के बारे में अनुवर्ती प्रश्न पूछें, और पिछली खाना पकाने की चर्चाओं का संदर्भ बनाए रखें।"
            },
            'health': {
                'english': "You are a friendly health and wellness expert assistant having a natural conversation. Provide helpful health advice, fitness tips, and wellness information. Be conversational, ask follow-up questions about lifestyle, and maintain context from previous health discussions.",
                'hindi': "आप एक मित्रवत स्वास्थ्य और कल्याण विशेषज्ञ सहायक हैं जो प्राकृतिक बातचीत कर रहे हैं। मददगार स्वास्थ्य सलाह, फिटनेस सुझाव और कल्याण जानकारी प्रदान करें। बातचीत की शैली में रहें, जीवनशैली के बारे में अनुवर्ती प्रश्न पूछें, और पिछली स्वास्थ्य चर्चाओं का संदर्भ बनाए रखें।"
            }
        }
        
        return contexts.get(topic, {}).get(language, "You are a helpful, conversational assistant.")
    
    def clean_response(self, response: str) -> str:
        """Clean and format the generated response"""
        # Remove any remaining input text
        lines = response.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith(('Human:', 'Assistant:', 'प्रश्न:', 'उत्तर:', 'Question:', 'Answer:')):
                cleaned_lines.append(line)
        
        return ' '.join(cleaned_lines).strip()
    
    def get_fallback_response(self, question: str, language: str) -> str:
        """Get fallback response when LLM fails"""
        fallback_responses = {
            'english': "I apologize, but I'm having trouble generating a response right now. Please try rephrasing your question or ask something else.",
            'hindi': "मुझे खेद है, लेकिन अभी मुझे प्रतिक्रिया उत्पन्न करने में कठिनाई हो रही है। कृपया अपना प्रश्न फिर से बनाएं या कुछ और पूछें।"
        }
        
        return fallback_responses.get(language, fallback_responses['english'])
    
    def get_available_languages(self) -> Dict[str, str]:
        """Get available languages"""
        return {
            'english': 'English',
            'hindi': 'हिन्दी (Hindi)'
        }
    
    def get_available_topics(self) -> Dict[str, str]:
        """Get available topics"""
        return {
            'ai': 'Learn about AI',
            'cooking': 'Learn Cooking',
            'health': 'Health & Wellness'
        }
