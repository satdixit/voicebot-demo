# Tamil PF Complaint Registration Voice Bot

A fully working Python application for a Tamil-speaking complaint registration voice bot that runs locally and uses a local LLM for dialogue understanding and response generation.

## Features

- **Tamil Voice Input**: Accepts voice input in Tamil using Whisper speech-to-text
- **Local LLM Processing**: Uses Ollama with local models for Tamil dialogue understanding
- **Tamil Speech Output**: Responds in Tamil using Google Text-to-Speech (gTTS)
- **Complaint Registration**: Collects and stores complaint details (name, PF number, issue description)
- **Web Interface**: Simple Gradio-based web interface with microphone input
- **Local Storage**: Saves all conversations and complaints in JSON format with UTF-8 encoding
- **Fully Offline**: Can operate completely offline once models are downloaded

## Prerequisites

1. **Python 3.8+** installed on your system
2. **Ollama** installed and running (visit: https://ollama.ai/)
3. **Microphone** access for voice input
4. **Internet connection** (initially for downloading models)

## Installation

1. **Clone or download** this repository to your local machine

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install and setup Ollama**:
   - Visit https://ollama.ai/ and install Ollama
   - Start Ollama service
   - Pull TinyLlama (recommended lightweight model - perfect for local operation):
     ```bash
     ollama pull tinyllama
     ```
     Or use other lightweight models:
     ```bash
     ollama pull phi
     ```
     or
     ```bash
     ollama pull mistral
     ```

4. **Verify installation**:
   ```bash
   ollama list
   ```

## Usage

1. **Start the bot**:
   ```bash
   python tamil_pf_bot.py
   ```

2. **Access the web interface**:
   - The bot will launch a web interface at `http://localhost:7860`
   - Open your web browser and navigate to this URL

3. **Register a complaint**:
   - Click the microphone button in the web interface
   - Speak your complaint in Tamil
   - The bot will transcribe your speech, process it through the LLM, and respond in Tamil
   - Your complaint will be automatically saved to `complaints.json`

## How It Works

1. **Voice Input**: User speaks Tamil complaint into microphone
2. **Speech-to-Text**: Whisper transcribes Tamil speech to text
3. **LLM Processing**: Local Ollama model processes the text and generates Tamil response
4. **Text-to-Speech**: gTTS converts Tamil response to audio
5. **Audio Output**: Bot plays Tamil response to user
6. **Data Storage**: Conversation and complaint details saved to `complaints.json`

## File Structure

```
tamil_pf_bot/
├── tamil_pf_bot.py          # Main application file
├── requirements.txt         # Python dependencies
├── complaints.json          # Generated complaint storage (created automatically)
└── README.md               # This file
```

## Configuration

### Changing the LLM Model

The bot uses TinyLlama by default (lightweight and optimized for local operation). To use a different Ollama model, modify the `ollama_model` parameter in the `ReasoningEngine` class initialization:

```python
self.ollama_model = "phi"  # Change to your preferred model
```

Available lightweight models: `tinyllama`, `phi`, `mistral`

### Customizing the System Prompt

The LLM system prompt can be modified in the `get_llm_response` method to change the bot's behavior and responses.

## Troubleshooting

### Common Issues

1. **"No Ollama models available"**:
   - Ensure Ollama is installed and running
   - Install TinyLlama (recommended lightweight model): `ollama pull tinyllama`
   - Or install other models: `ollama pull phi` or `ollama pull mistral`

2. **"Failed to load Whisper model"**:
   - Ensure you have sufficient disk space
   - Check internet connection for initial model download

3. **Audio not working**:
   - Check microphone permissions
   - Ensure audio drivers are properly installed

4. **Tamil text not displaying correctly**:
   - Ensure your terminal/browser supports UTF-8 encoding
   - Check that Tamil fonts are installed

### Performance Tips

- Use smaller Whisper models (`tiny`, `base`) for faster processing
- Use TinyLlama (default) - a lightweight model optimized for local operation
- Close other applications to free up system resources

## Data Privacy

- All data is stored locally on your machine
- No data is sent to external servers (except for gTTS which requires internet)
- Complaints are saved in `complaints.json` with UTF-8 encoding
- You have full control over your data

## Example Complaints

The bot can handle various types of Tamil complaints such as:

- "என் பெயர் ராமன். என் வருமான வரி எண் 123456789. என் வருமான வரி பணம் கிடைக்கவில்லை."
- "நான் சுந்தர். என் வருமான வரி பிரச்சினை பற்றி புகார் செய்ய விரும்புகிறேன்."

## Technical Details

- **Speech Recognition**: OpenAI Whisper (base model)
- **Language Model**: Ollama with TinyLlama (lightweight, optimized for local operation)
- **Text-to-Speech**: Google Text-to-Speech (gTTS)
- **Web Interface**: Gradio
- **Data Format**: JSON with UTF-8 encoding
- **Audio Format**: MP3 for output

## License

This project is provided as-is for educational and demonstration purposes.

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Ensure all dependencies are properly installed
3. Verify Ollama is running and has models available
4. Check system audio permissions

---

**Note**: This bot is designed for Tamil language processing and works best with clear Tamil speech input. Ensure you speak clearly and at a moderate pace for best results.
