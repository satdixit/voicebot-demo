# Tamil PF Bot - Modular Structure

This document describes the new modular structure of the Tamil PF Bot, which has been broken down into separate, testable components for better debugging and maintenance.

## Architecture Overview

The bot is now organized into the following modules:

```
tamil_pf_bot/
├── speech_to_text.py      # Audio transcription using Whisper
├── reasoning_engine.py    # LLM-based response generation using RAG
├── text_to_speech.py      # Audio generation using gTTS
├── bot_orchestrator.py    # Main coordinator for all components
├── tamil_pf_bot.py        # Main entry point and Gradio interface
├── rag_system.py          # RAG system (existing)
├── pf_knowledge_base.py   # Knowledge base (existing)
└── tests/
    ├── test_speech_to_text.py
    ├── test_reasoning_engine.py
    ├── test_text_to_speech.py
    └── test_bot_orchestrator.py
```

## Module Descriptions

### 1. Speech-to-Text Module (`speech_to_text.py`)

**Purpose**: Handles audio transcription using Whisper model.

**Key Features**:
- Tamil language support
- Audio file validation
- Error handling and logging
- Model reloading capability
- Support for multiple audio formats

**Main Class**: `SpeechToTextProcessor`

**Key Methods**:
- `transcribe_audio(audio_file_path, language="ta")` - Convert audio to text
- `is_audio_file_valid(audio_file_path)` - Validate audio file
- `get_supported_languages()` - Get list of supported languages
- `reload_model(model_name=None)` - Reload Whisper model

### 2. Reasoning Engine Module (`reasoning_engine.py`)

**Purpose**: Handles LLM-based response generation using RAG system.

**Key Features**:
- Integration with Ollama models
- Conversation state management
- Complaint information extraction
- Tamil response generation
- English translation

**Main Class**: `ReasoningEngine`

**Key Methods**:
- `generate_response(user_input, conversation_history=None)` - Generate Tamil response
- `extract_complaint_info(user_input, llm_response)` - Extract complaint details
- `get_conversation_history()` - Get formatted conversation history
- `is_complaint_complete()` - Check if complaint has enough information
- `reset_conversation()` - Reset conversation state

### 3. Text-to-Speech Module (`text_to_speech.py`)

**Purpose**: Handles audio generation using gTTS.

**Key Features**:
- Tamil language support
- Text validation
- Multiple text processing
- Temporary file management
- Error handling

**Main Class**: `TextToSpeechProcessor`

**Key Methods**:
- `convert_to_speech(text, output_path=None)` - Convert text to audio
- `convert_multiple_texts(texts, output_dir=None)` - Process multiple texts
- `validate_text(text)` - Validate text before processing
- `cleanup_temp_files()` - Clean up temporary files
- `set_language(language)` - Set TTS language

### 4. Bot Orchestrator Module (`bot_orchestrator.py`)

**Purpose**: Coordinates all components and manages the overall workflow.

**Key Features**:
- Component initialization
- Voice input processing pipeline
- Text input processing
- Complaint saving
- System status monitoring
- Error handling and recovery

**Main Class**: `TamilPFBotOrchestrator`

**Key Methods**:
- `process_voice_input(audio_file_path)` - Main voice processing pipeline
- `process_text_input(text_input)` - Text processing pipeline
- `save_complaint()` - Save complaint to JSON file
- `get_system_status()` - Get status of all components
- `reset_conversation()` - Reset conversation state

### 5. Main Bot Module (`tamil_pf_bot.py`)

**Purpose**: Main entry point and Gradio web interface.

**Key Features**:
- Simplified interface using orchestrator
- Gradio web UI
- Error handling
- System status display

**Main Class**: `TamilPFBot`

## Testing

### Running Tests

1. **Run all tests**:
   ```bash
   python run_tests.py
   ```

2. **Run specific test module**:
   ```bash
   python run_tests.py test_speech_to_text
   python run_tests.py test_reasoning_engine
   python run_tests.py test_text_to_speech
   python run_tests.py test_bot_orchestrator
   ```

3. **Debug components individually**:
   ```bash
   python debug_components.py
   ```

### Test Coverage

Each module has comprehensive unit tests covering:
- Initialization and configuration
- Success scenarios
- Error handling
- Edge cases
- Input validation
- Output verification

## Debugging

### Component Debugging

Use the `debug_components.py` script to test individual components:

```bash
python debug_components.py
```

This will:
- Test each component individually
- Show detailed error messages
- Provide a summary of working/failing components
- Help identify specific issues

### Common Issues and Solutions

1. **Whisper Model Loading Issues**:
   - Ensure Whisper is installed: `pip install openai-whisper`
   - Check available disk space for model download
   - Try using a smaller model (e.g., "tiny" instead of "base")

2. **Ollama Connection Issues**:
   - Ensure Ollama is installed and running
   - Check if models are available: `ollama list`
   - Install required model: `ollama pull llama2:chat`

3. **gTTS Issues**:
   - Check internet connection (gTTS requires internet)
   - Verify text is not empty or too long
   - Check for problematic characters in text

4. **Audio File Issues**:
   - Ensure audio file exists and is accessible
   - Check file format (supported: .wav, .mp3, .m4a, .flac, .ogg)
   - Verify file is not empty or corrupted

## Benefits of Modular Structure

1. **Easier Debugging**: Each component can be tested independently
2. **Better Error Isolation**: Issues can be pinpointed to specific components
3. **Improved Maintainability**: Changes to one component don't affect others
4. **Enhanced Testing**: Comprehensive unit tests for each component
5. **Better Code Organization**: Clear separation of concerns
6. **Easier Development**: New features can be added to specific components

## Usage

### Basic Usage

```python
from bot_orchestrator import TamilPFBotOrchestrator

# Initialize the bot
bot = TamilPFBotOrchestrator()

# Process voice input
result = bot.process_voice_input("path/to/audio.wav")
if result["success"]:
    print(f"Tamil response: {result['tamil_response']}")
    print(f"English translation: {result['english_translation']}")
    print(f"Audio response: {result['audio_response']}")
else:
    print(f"Error: {result['error']}")

# Process text input
result = bot.process_text_input("வணக்கம்")
print(f"Response: {result['tamil_response']}")

# Get system status
status = bot.get_system_status()
print(f"System status: {status['overall_status']}")
```

### Running the Full Application

```bash
python tamil_pf_bot.py
```

This will start the Gradio web interface where you can interact with the bot through the web UI.

## Dependencies

Make sure all dependencies are installed:

```bash
pip install -r requirements.txt
```

Key dependencies:
- `openai-whisper` - Speech-to-text
- `ollama` - LLM integration
- `gtts` - Text-to-speech
- `gradio` - Web interface
- `rag_system` - RAG functionality (local module)

## Troubleshooting

If you encounter issues:

1. Run the debug script: `python debug_components.py`
2. Check the logs for detailed error messages
3. Verify all dependencies are installed
4. Ensure Ollama is running and models are available
5. Check file permissions and disk space
6. Test individual components using the unit tests

The modular structure makes it much easier to identify and fix specific issues in the Tamil PF Bot system.
