# AI Voice Agent - Version 1.0

A conversational AI voice agent with multi-language support, topic selection, and intelligent question matching.

## 🌟 Features

### Core Functionality
- **Voice Input Processing**: Real-time speech recognition in English and Hindi
- **Text Input Processing**: Type questions directly for faster interaction
- **Text-to-Speech Output**: Browser-native TTS with server fallback
- **Multi-Language Support**: English and Hindi with automatic language detection
- **Topic Selection**: Choose from AI, Cooking, or Health & Wellness topics

### AI & Conversation Features
- **Intelligent Question Matching**: TF-IDF vectorization with cosine similarity
- **80% Confidence Threshold**: Only provides answers when confidence is high
- **Conversation Memory**: Maintains context across multiple exchanges
- **Pleasantries Handling**: Natural greetings, thanks, and goodbyes
- **Follow-up Questions**: Context-aware responses to related questions
- **LLM Integration**: Hugging Face Transformers support (configurable)

### User Experience
- **Modern Web Interface**: Clean, responsive design
- **Real-time Confidence Scoring**: Visual feedback on answer quality
- **Sample Questions**: Click-to-ask predefined questions
- **Stop Speaking**: Interrupt TTS playback anytime
- **Clear Conversation**: Reset conversation history
- **Error Handling**: Graceful degradation for network issues

## 🚀 Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd voicebot-demo
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Run the application**:
```bash
python app.py
```

4. **Open your browser** and go to `http://localhost:5001`

## 📖 Usage

### Basic Interaction
1. **Select Language**: Choose English or Hindi from the dropdown
2. **Select Topic**: Choose AI, Cooking, or Health & Wellness
3. **Ask Questions**: Use voice input (click microphone) or type directly
4. **Get Responses**: Receive contextual answers with confidence scores

### Voice Commands
- Click microphone button to start recording
- Speak clearly in your selected language
- System automatically detects language and processes accordingly

### Sample Questions
- Click on sample questions to quickly test the system
- Questions update based on selected topic and language

### Conversation Features
- **Greetings**: Say "Hi", "Hello", "नमस्ते" for friendly responses
- **Follow-ups**: Ask "Tell me more", "What about...", "And what else?"
- **Thanks**: Say "Thank you", "धन्यवाद" for appreciative responses
- **Goodbye**: Say "Bye", "अलविदा" for polite farewells

## 🏗️ Architecture

### Backend Components
- **Flask Application** (`app.py`): Main web server and API endpoints
- **AI Agent** (`ai_agent.py`): Core AI logic and question matching
- **Conversation Manager** (`conversation_manager.py`): Memory and context handling
- **LLM Manager** (`llm_manager.py`): Hugging Face Transformers integration

### Frontend Components
- **HTML Template** (`templates/index.html`): User interface structure
- **CSS Styling** (`static/css/style.css`): Modern, responsive design
- **JavaScript** (`static/js/app.js`): Interactive functionality and API calls

### Question Banks
- **AI Topic**: `question_banks/ai.json` (English), `question_banks/ai_hindi.json` (Hindi)
- **Cooking Topic**: `question_banks/cooking.json` (English), `question_banks/cooking_hindi.json` (Hindi)
- **Health Topic**: `question_banks/health.json` (English), `question_banks/health_hindi.json` (Hindi)

## 🔧 Configuration

### Model Settings
- **LLM Integration**: Configurable in `llm_manager.py`
- **Confidence Threshold**: Set to 80% for high-quality responses
- **Conversation Memory**: Tracks last 10 interactions

### Language Support
- **English**: Full conversational support with question banks
- **Hindi**: Complete Hindi conversation support with question banks
- **Speech Recognition**: Automatic language detection based on UI selection

### TTS Settings
- **Browser TTS**: Primary method (more reliable)
- **Server TTS**: Fallback using pyttsx3
- **Language-specific**: Automatic language selection for TTS

## 📁 File Structure

```
voicebot-demo/
├── app.py                          # Main Flask application
├── ai_agent.py                     # AI logic and question matching
├── conversation_manager.py         # Conversation memory and context
├── llm_manager.py                  # LLM integration (Hugging Face)
├── requirements.txt                # Python dependencies
├── question_banks/                 # Question databases
│   ├── ai.json                    # AI questions (English)
│   ├── ai_hindi.json              # AI questions (Hindi)
│   ├── cooking.json               # Cooking questions (English)
│   ├── cooking_hindi.json         # Cooking questions (Hindi)
│   ├── health.json                # Health questions (English)
│   └── health_hindi.json          # Health questions (Hindi)
├── templates/
│   └── index.html                 # Web interface template
└── static/
    ├── css/
    │   └── style.css              # Modern styling
    └── js/
        └── app.js                 # Frontend functionality
```

## 🎯 API Endpoints

- `POST /process_text` - Process text input
- `POST /process_voice` - Process voice input
- `POST /speak` - Text-to-speech output
- `GET /get_questions` - Get available questions
- `GET /get_topics` - Get available topics
- `POST /set_topic` - Change current topic
- `GET /get_languages` - Get available languages
- `POST /set_language` - Change current language
- `POST /clear_conversation` - Clear conversation history
- `GET /get_conversation_history` - Get conversation history

## 🔍 Technical Details

### AI Matching Algorithm
- **TF-IDF Vectorization**: Converts questions to numerical vectors
- **Cosine Similarity**: Measures similarity between user input and stored questions
- **Confidence Scoring**: Provides quality metrics for responses
- **Threshold Filtering**: Only returns high-confidence matches (80%+)

### Speech Processing
- **Google Speech Recognition**: Primary speech-to-text service
- **Language Detection**: Automatic language selection based on UI
- **Error Handling**: Graceful fallback for recognition failures
- **Multi-format Support**: Handles WAV, WebM, and MP4 audio formats

### Conversation Management
- **Memory System**: Tracks conversation history and context
- **Pleasantry Detection**: Recognizes greetings, thanks, and goodbyes
- **Follow-up Handling**: Maintains context for related questions
- **Language Awareness**: Provides language-specific responses

## 🐛 Troubleshooting

### Common Issues
1. **Voice Recognition Not Working**: 
   - Check microphone permissions
   - Try text input as alternative
   - Ensure stable internet connection

2. **TTS Not Working**:
   - Browser TTS is primary method
   - Check browser permissions
   - Server TTS is fallback option

3. **Network Errors**:
   - LLM models are disabled by default to avoid network issues
   - System uses question banks for reliable responses
   - Check internet connection for speech recognition

4. **Language Issues**:
   - Ensure language is selected in UI
   - Check that corresponding question bank exists
   - Verify speech recognition language settings

### Debug Mode
- Application runs in debug mode by default
- Check console for detailed error messages
- Use browser developer tools for frontend debugging

## 📝 Version Information

**Version 1.0** - Initial Release
- Multi-language support (English, Hindi)
- Topic selection (AI, Cooking, Health)
- Conversational AI with memory
- 80% confidence threshold
- Voice and text input/output
- Modern web interface

## 🔮 Future Enhancements (Version 2.0)

- Additional languages support
- More topic categories
- Enhanced LLM integration
- User authentication
- Conversation analytics
- Mobile app version

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests for Version 2.0 development.

---

**AI Voice Agent v1.0** - A conversational AI assistant for the modern web.