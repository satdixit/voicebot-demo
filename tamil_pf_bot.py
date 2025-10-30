#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tamil PF Complaint Registration Voice Bot
A local voice bot that accepts Tamil voice input, processes complaints through a local LLM,
and responds with Tamil speech synthesis.

This is the main entry point that uses the modular components.
"""

import gradio as gr
import logging
from bot_orchestrator import TamilPFBotOrchestrator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TamilPFBot:
    def __init__(self):
        """Initialize the Tamil PF Bot with all required components."""
        # Initialize the orchestrator which manages all components
        self.orchestrator = TamilPFBotOrchestrator()
    def process_voice_input(self, audio_file):
        """Main processing function for voice input."""
        result = self.orchestrator.process_voice_input(audio_file)
        
        if result["success"]:
            return (
                result["tamil_response"],
                result["audio_response"],
                result["english_translation"],
                result["conversation_history"],
                result.get("transcribed_text", "No transcription available")
            )
        else:
            return (
                result["tamil_response"],
                result["audio_response"],
                result["english_translation"],
                result["conversation_history"],
                result.get("transcribed_text", "Transcription failed")
            )
    
    def get_conversation_history(self):
        """Get formatted conversation history for display."""
        return self.orchestrator.get_conversation_history()
    
    def reset_conversation(self):
        """Reset the conversation state."""
        self.orchestrator.reset_conversation()
    
    def get_system_status(self):
        """Get the status of all system components."""
        return self.orchestrator.get_system_status()

def create_gradio_interface():
    """Create and configure the Gradio web interface."""
    
    # Initialize the bot
    bot = TamilPFBot()
    
    def simple_translate_tamil_to_english(tamil_text):
        """Simple translation function for Tamil to English."""
        if not tamil_text or tamil_text in ["No audio input", "Transcription failed", "No input yet"]:
            return tamil_text
        
        # Simple translation mapping for common Tamil phrases
        translations = {
            "வணக்கம்": "Hello",
            "என் பெயர்": "My name is",
            "வருமான வரி எண்": "PF number",
            "பிரச்சினை": "problem",
            "புகார்": "complaint",
            "உதவி": "help",
            "நன்றி": "thank you",
            "மன்னிக்கவும்": "sorry",
            "ஆம்": "yes",
            "இல்லை": "no"
        }
        
        # Try to find partial matches
        for tamil, english in translations.items():
            if tamil in tamil_text:
                return f"[Tamil: {tamil_text}] [English: {tamil_text.replace(tamil, english)}]"
        
        return f"[Tamil: {tamil_text}] [English: Translation not available]"
    
    def process_audio(audio_file):
        """Gradio interface function for processing audio."""
        if audio_file is None:
            return "No audio input", "No audio input", "ஆடியோ கோப்பு தேர்ந்தெடுக்கவும்.", "Please select an audio file.", None, bot.get_conversation_history()
        
        response_text, response_audio, english_translation, conversation_history, transcribed_text = bot.process_voice_input(audio_file)
        transcribed_english = simple_translate_tamil_to_english(transcribed_text)
        return transcribed_text, transcribed_english, response_text, english_translation, response_audio, conversation_history
    
    def process_text(text_input):
        """Gradio interface function for processing text input."""
        if not text_input or not text_input.strip():
            return "No text input", "No text input", "உரை உள்ளீடு தேவை.", "Text input required.", None, bot.get_conversation_history()
        
        # Process text input directly through the reasoning engine
        result = bot.orchestrator.reasoning_engine.generate_response(text_input)
        
        if result["success"]:
            tamil_response = result["tamil_response"]
            english_translation = result["english_translation"]
            conversation_history = bot.get_conversation_history()
            
            # Generate audio response
            tts_result = bot.orchestrator.text_to_speech.convert_to_speech(tamil_response)
            audio_response = tts_result["audio_path"] if tts_result["success"] else None
            
            # Simple translation for display
            text_english = simple_translate_tamil_to_english(text_input)
            
            return text_input, text_english, tamil_response, english_translation, audio_response, conversation_history
        else:
            return text_input, simple_translate_tamil_to_english(text_input), result["tamil_response"], result["english_translation"], None, bot.get_conversation_history()
    
    def reset_conversation():
        """Reset the conversation."""
        bot.reset_conversation()
        return "No input yet", "No input yet", "Conversation reset. You can start a new complaint.", bot.get_conversation_history()
    
    # Create Gradio interface
    with gr.Blocks(title="தமிழ் வருமான வரி புகார் போட் | Tamil PF Complaint Bot", theme=gr.themes.Soft()) as interface:
        gr.Markdown("""
        # தமிழ் வருமான வரி புகார் போட் | Tamil PF Complaint Registration Voice Bot
        
        இந்த போட் உங்களின் வருமான வரி புகார்களை தமிழில் பதிவு செய்ய உதவுகிறது.  
        This bot helps you register your PF complaints in Tamil.
        
        **பயன்பாட்டு வழிமுறை | Usage Instructions:**
        
        **வாய்ஸ் உள்ளீடு | Voice Input:**
        1. கீழே உள்ள மைக்ரோஃபோன் பொத்தானை கிளிக் செய்யவும் | Click the microphone button below
        2. உங்கள் புகாரை தமிழில் பேசவும் | Speak your complaint in Tamil
        
        **உரை உள்ளீடு | Text Input (for testing):**
        1. கீழே உள்ள உரை பெட்டியில் தட்டச்சு செய்யவும் | Type your complaint in the text box below
        2. "உரை புகாரை செயலாக்கு" பொத்தானை கிளிக் செய்யவும் | Click "Process Text Complaint" button
        
        **பொதுவான வழிமுறை | General Process:**
        3. உங்கள் உள்ளீடு தமிழில் மற்றும் ஆங்கிலத்தில் காட்டப்படும் | Your input will be shown in both Tamil and English
        4. போட் உங்கள் புகாரை புரிந்துகொண்டு பதிலளிக்கும் | The bot will understand and respond to your complaint
        5. உங்கள் புகார் தானாகவே சேமிக்கப்படும் | Your complaint will be automatically saved
        
        **Example Tamil Complaint:**
        "என் பெயர் ராமன். என் வருமான வரி எண் 123456789. என் வருமான வரி பணம் கிடைக்கவில்லை."
        
        **English Translation:**
        "My name is Raman. My PF number is 123456789. I haven't received my PF money."
        """)
        
        with gr.Row():
            with gr.Column(scale=1):
                # Voice Input Section
                audio_input = gr.Audio(
                    sources=["microphone"],
                    type="filepath",
                    label="உங்கள் புகாரை பேசவும் | Speak your complaint"
                )
                
                # Text Input Section
                text_input = gr.Textbox(
                    label="உரை உள்ளீடு | Text Input (for testing)",
                    placeholder="உங்கள் புகாரை தமிழில் தட்டச்சு செய்யவும்... | Type your complaint in Tamil here...",
                    lines=3
                )
                
                with gr.Row():
                    process_audio_btn = gr.Button("வாய்ஸ் புகாரை செயலாக்கு | Process Voice Complaint", variant="primary")
                    process_text_btn = gr.Button("உரை புகாரை செயலாக்கு | Process Text Complaint", variant="secondary")
                    reset_btn = gr.Button("புதிய உரையாடல் | New Conversation", variant="stop")
            
            with gr.Column(scale=2):
                conversation_display = gr.Textbox(
                    label="உரையாடல் வரலாறு | Conversation History",
                    lines=8,
                    interactive=False,
                    value="No conversation yet. Start by speaking your complaint."
                )
        
        with gr.Row():
            with gr.Column():
                transcribed_text = gr.Textbox(
                    label="உங்கள் உள்ளீடு (தமிழ்) | Your Input (Tamil)",
                    lines=2,
                    interactive=False,
                    placeholder="Transcribed speech will appear here..."
                )
                
                transcribed_english = gr.Textbox(
                    label="English Translation of Your Input",
                    lines=2,
                    interactive=False,
                    placeholder="English translation of your speech will appear here..."
                )
                
                response_text = gr.Textbox(
                    label="போட் பதில் (தமிழ்) | Bot Response (Tamil)",
                    lines=3,
                    interactive=False
                )
                
                english_response = gr.Textbox(
                    label="English Translation",
                    lines=3,
                    interactive=False
                )
                
                response_audio = gr.Audio(
                    label="போட் ஆடியோ பதில் | Bot Audio Response",
                    interactive=False
                )
        
        # Process audio button click
        process_audio_btn.click(
            fn=process_audio,
            inputs=[audio_input],
            outputs=[transcribed_text, transcribed_english, response_text, english_response, response_audio, conversation_display]
        )
        
        # Process text button click
        process_text_btn.click(
            fn=process_text,
            inputs=[text_input],
            outputs=[transcribed_text, transcribed_english, response_text, english_response, response_audio, conversation_display]
        )
        
        # Auto-process when audio is uploaded
        audio_input.change(
            fn=process_audio,
            inputs=[audio_input],
            outputs=[transcribed_text, transcribed_english, response_text, english_response, response_audio, conversation_display]
        )
        
        # Reset conversation button
        reset_btn.click(
            fn=reset_conversation,
            inputs=[],
            outputs=[transcribed_text, transcribed_english, response_text, conversation_display]
        )
        
        # Add footer
        gr.Markdown("""
        ---
        **குறிப்பு | Note:** இந்த போட் உங்கள் புகார்களை உள்ளூரில் சேமிக்கிறது. உங்கள் தனியுரிமை பாதுகாக்கப்படுகிறது.  
        This bot saves your complaints locally. Your privacy is protected.
        
        **Supported Languages:** Tamil (Primary), English (Translation)  
        **தொழில்நுட்பம் | Technology:** Whisper (Speech-to-Text), Ollama (LLM), gTTS (Text-to-Speech)
        """)
    
    return interface

def main():
    """Main function to run the Tamil PF Bot."""
    try:
        logger.info("Starting Tamil PF Complaint Registration Voice Bot...")
        
        # Create and launch Gradio interface
        interface = create_gradio_interface()
        
        logger.info("Launching web interface...")
        interface.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=False,
            show_error=True,
            quiet=False
        )
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")
        print(f"Error: {e}")
        print("\nPlease ensure all dependencies are installed:")
        print("pip install -r requirements.txt")
        print("\nAlso ensure Ollama is installed and running:")
        print("Visit: https://ollama.ai/")

if __name__ == "__main__":
    main()
