#!/usr/bin/env python3
"""
Model Downloader Script for Voicebot Demo
Downloads and caches the required LLM models for English and Hindi
"""

import os
import sys
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def download_model(model_name, model_type="generation"):
    """Download and cache a model"""
    try:
        logger.info(f"Downloading model: {model_name}")
        
        # Create cache directory
        cache_dir = os.path.expanduser("~/.cache/huggingface/transformers")
        os.makedirs(cache_dir, exist_ok=True)
        
        # Download tokenizer
        logger.info(f"Downloading tokenizer for {model_name}...")
        tokenizer = AutoTokenizer.from_pretrained(
            model_name,
            cache_dir=cache_dir,
            padding_side='left'
        )
        
        # Add padding token if not exists
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        
        # Download model
        logger.info(f"Downloading model {model_name}...")
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            cache_dir=cache_dir,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            device_map="auto" if torch.cuda.is_available() else None
        )
        
        # Test the model with a simple generation
        logger.info(f"Testing model {model_name}...")
        test_pipeline = pipeline(
            model_type,
            model=model,
            tokenizer=tokenizer,
            device=0 if torch.cuda.is_available() else -1
        )
        
        # Simple test
        if model_type == "text-generation":
            test_input = "Hello, how are you?"
        else:
            test_input = "Human: Hello\nAssistant:"
            
        test_output = test_pipeline(
            test_input,
            max_length=50,
            temperature=0.7,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
            num_return_sequences=1
        )
        
        logger.info(f"✅ Model {model_name} downloaded and tested successfully!")
        logger.info(f"Test output: {test_output[0]['generated_text'][:100]}...")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error downloading model {model_name}: {e}")
        return False

def main():
    """Download all required models"""
    logger.info("🚀 Starting model download process...")
    
    # Models to download
    models_to_download = [
        {
            'name': 'gpt2',
            'type': 'text-generation',
            'description': 'Lightweight English text generation model'
        },
        {
            'name': 'xlm-roberta-base', 
            'type': 'text-generation',
            'description': 'Multilingual model (supports Hindi)'
        }
    ]
    
    success_count = 0
    total_models = len(models_to_download)
    
    for model_info in models_to_download:
        logger.info(f"\n📦 Downloading {model_info['description']}...")
        if download_model(model_info['name'], model_info['type']):
            success_count += 1
        else:
            logger.warning(f"⚠️  Failed to download {model_info['name']}")
    
    logger.info(f"\n🎯 Download Summary:")
    logger.info(f"✅ Successfully downloaded: {success_count}/{total_models} models")
    
    if success_count == total_models:
        logger.info("🎉 All models downloaded successfully! Your voicebot is ready to use.")
    else:
        logger.warning("⚠️  Some models failed to download. The voicebot will use fallback responses.")
    
    logger.info("\n🔧 To test the models, run:")
    logger.info("   python test_models.py")

if __name__ == "__main__":
    main()
