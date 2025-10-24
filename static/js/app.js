class VoiceAgent {
    constructor() {
        this.isRecording = false;
        this.mediaRecorder = null;
        this.audioChunks = [];
        this.initElements();
        this.bindEvents();
        this.loadSampleQuestions();
    }

    initElements() {
        this.voiceBtn = document.getElementById('voiceBtn');
        this.textInput = document.getElementById('textInput');
        this.textBtn = document.getElementById('textBtn');
        this.recordingIndicator = document.getElementById('recordingIndicator');
        this.responseContainer = document.getElementById('responseContainer');
        this.confidenceMeter = document.getElementById('confidenceMeter');
        this.confidenceFill = document.getElementById('confidenceFill');
        this.confidenceText = document.getElementById('confidenceText');
        this.speakBtn = document.getElementById('speakBtn');
        this.stopBtn = document.getElementById('stopBtn');
        this.clearBtn = document.getElementById('clearBtn');
        this.clearConversationBtn = document.getElementById('clearConversationBtn');
        this.questionsGrid = document.getElementById('questionsGrid');
        this.topicSelect = document.getElementById('topicSelect');
        this.languageSelect = document.getElementById('languageSelect');
        
        // Initialize speech synthesis
        this.currentUtterance = null;
        this.currentTopic = 'ai';
        this.currentLanguage = 'english';
    }

    bindEvents() {
        this.voiceBtn.addEventListener('click', () => this.toggleVoiceRecording());
        this.textBtn.addEventListener('click', () => this.sendTextQuery());
        this.textInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendTextQuery();
            }
        });
        this.speakBtn.addEventListener('click', () => this.speakResponse());
        this.stopBtn.addEventListener('click', () => this.stopSpeaking());
        this.clearBtn.addEventListener('click', () => this.clearResponse());
        this.clearConversationBtn.addEventListener('click', () => this.clearConversation());
        this.topicSelect.addEventListener('change', () => this.changeTopic());
        this.languageSelect.addEventListener('change', () => this.changeLanguage());
    }

    async toggleVoiceRecording() {
        if (!this.isRecording) {
            // Try browser speech recognition first (more reliable)
            if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
                this.startBrowserSpeechRecognition();
            } else {
                // Fallback to media recorder
                await this.startRecording();
            }
        } else {
            this.stopRecording();
        }
    }

    async startRecording() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            
            // Try to use WAV format if available, otherwise use webm
            const mimeTypes = [
                'audio/wav',
                'audio/webm;codecs=opus',
                'audio/webm',
                'audio/mp4'
            ];
            
            let mimeType = mimeTypes.find(type => MediaRecorder.isTypeSupported(type));
            if (!mimeType) {
                mimeType = 'audio/webm'; // fallback
            }
            
            this.mediaRecorder = new MediaRecorder(stream, { mimeType: mimeType });
            this.audioChunks = [];

            this.mediaRecorder.ondataavailable = (event) => {
                this.audioChunks.push(event.data);
            };

            this.mediaRecorder.onstop = () => {
                this.processAudioRecording();
            };

            this.mediaRecorder.start();
            this.isRecording = true;
            this.updateRecordingUI(true);
        } catch (error) {
            console.error('Error accessing microphone:', error);
            this.showError('Microphone access denied. Please allow microphone access and try again.');
        }
    }

    stopRecording() {
        if (this.mediaRecorder && this.isRecording) {
            this.mediaRecorder.stop();
            this.mediaRecorder.stream.getTracks().forEach(track => track.stop());
            this.isRecording = false;
            this.updateRecordingUI(false);
        }
        if (this.speechRecognition && this.isRecording) {
            this.speechRecognition.stop();
            this.isRecording = false;
            this.updateRecordingUI(false);
        }
    }

    startBrowserSpeechRecognition() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        this.speechRecognition = new SpeechRecognition();
        
        this.speechRecognition.continuous = false;
        this.speechRecognition.interimResults = false;
        
        // Set language based on current selection
        if (this.currentLanguage === 'hindi') {
            this.speechRecognition.lang = 'hi-IN'; // Hindi (India)
        } else {
            this.speechRecognition.lang = 'en-US'; // English (US)
        }

        this.speechRecognition.onstart = () => {
            this.isRecording = true;
            this.updateRecordingUI(true);
        };

        this.speechRecognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            this.processTextQuery(transcript);
        };

        this.speechRecognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            this.showError(`Speech recognition error: ${event.error}`);
            this.isRecording = false;
            this.updateRecordingUI(false);
        };

        this.speechRecognition.onend = () => {
            this.isRecording = false;
            this.updateRecordingUI(false);
        };

        this.speechRecognition.start();
    }

    updateRecordingUI(recording) {
        if (recording) {
            this.voiceBtn.classList.add('recording');
            
            // Language-specific stop button text
            const stopTexts = {
                'english': '<i class="fas fa-stop"></i><span>Stop Recording</span>',
                'hindi': '<i class="fas fa-stop"></i><span>रिकॉर्डिंग रोकें</span>'
            };
            
            const stopText = stopTexts[this.currentLanguage] || stopTexts['english'];
            this.voiceBtn.innerHTML = stopText;
            
            // Language-specific recording indicator text
            const recordingTexts = {
                'english': 'Listening...',
                'hindi': 'सुन रहा हूं...'
            };
            
            const recordingText = recordingTexts[this.currentLanguage] || recordingTexts['english'];
            this.recordingIndicator.innerHTML = `
                <div class="pulse"></div>
                <span>${recordingText}</span>
            `;
            
            this.recordingIndicator.style.display = 'flex';
        } else {
            this.voiceBtn.classList.remove('recording');
            
            // Language-specific voice button text
            const voiceTexts = {
                'english': '<i class="fas fa-microphone"></i><span>Voice Input</span>',
                'hindi': '<i class="fas fa-microphone"></i><span>आवाज़ इनपुट</span>'
            };
            
            const voiceText = voiceTexts[this.currentLanguage] || voiceTexts['english'];
            this.voiceBtn.innerHTML = voiceText;
            
            this.recordingIndicator.style.display = 'none';
        }
    }

    async processAudioRecording() {
        const audioBlob = new Blob(this.audioChunks, { type: 'audio/wav' });
        const formData = new FormData();
        formData.append('audio', audioBlob);

        this.showLoading();

        try {
            const response = await fetch('/process_voice', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                this.displayResponse(data.response, data.confidence);
            } else {
                this.showError(data.error || 'Error processing voice input');
            }
        } catch (error) {
            console.error('Error:', error);
            this.showError('Network error. Please try again.');
        }
    }

    async sendTextQuery() {
        const query = this.textInput.value.trim();
        if (!query) return;
        await this.processTextQuery(query);
        this.textInput.value = '';
    }

    async processTextQuery(query) {
        this.showLoading();

        try {
            const response = await fetch('/process_text', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ text: query })
            });

            const data = await response.json();

            if (data.success) {
                this.displayResponse(data.response, data.confidence);
            } else {
                this.showError(data.error || 'Error processing text input');
            }
        } catch (error) {
            console.error('Error:', error);
            this.showError('Network error. Please try again.');
        }
    }

    displayResponse(text, confidence) {
        this.responseContainer.innerHTML = `
            <div class="response-text">${text}</div>
        `;

        if (confidence !== undefined) {
            this.confidenceMeter.style.display = 'flex';
            this.confidenceFill.style.width = `${confidence * 100}%`;
            this.confidenceText.textContent = `${Math.round(confidence * 100)}%`;
        }

        this.speakBtn.style.display = 'inline-flex';
        this.speakBtn.setAttribute('data-text', text);
    }

    async speakResponse() {
        const text = this.speakBtn.getAttribute('data-text');
        if (!text) return;

        this.speakBtn.innerHTML = '<div class="loading"></div><span>Speaking...</span>';
        this.speakBtn.disabled = true;
        this.speakBtn.style.display = 'none';
        this.stopBtn.style.display = 'inline-flex';

        // Try browser's built-in TTS first (more reliable)
        if ('speechSynthesis' in window) {
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.rate = 0.9;
            utterance.pitch = 1;
            utterance.volume = 0.8;
            
            this.currentUtterance = utterance;
            
            utterance.onend = () => {
                this.speakBtn.innerHTML = '<i class="fas fa-volume-up"></i><span>Speak Response</span>';
                this.speakBtn.disabled = false;
                this.speakBtn.style.display = 'inline-flex';
                this.stopBtn.style.display = 'none';
                this.currentUtterance = null;
            };
            
            utterance.onerror = () => {
                this.speakBtn.innerHTML = '<i class="fas fa-volume-up"></i><span>Speak Response</span>';
                this.speakBtn.disabled = false;
                this.speakBtn.style.display = 'inline-flex';
                this.stopBtn.style.display = 'none';
                this.currentUtterance = null;
                this.fallbackToServerTTS(text);
            };
            
            speechSynthesis.speak(utterance);
            return;
        }

        // Fallback to server TTS
        this.fallbackToServerTTS(text);
    }

    async fallbackToServerTTS(text) {
        try {
            const response = await fetch('/speak', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ text: text })
            });

            const data = await response.json();

            if (data.success) {
                // Reset button after a delay
                setTimeout(() => {
                    this.speakBtn.innerHTML = '<i class="fas fa-volume-up"></i><span>Speak Response</span>';
                    this.speakBtn.disabled = false;
                    this.speakBtn.style.display = 'inline-flex';
                    this.stopBtn.style.display = 'none';
                }, 2000);
            } else {
                this.showError(data.error || 'Error with text-to-speech');
                this.speakBtn.innerHTML = '<i class="fas fa-volume-up"></i><span>Speak Response</span>';
                this.speakBtn.disabled = false;
                this.speakBtn.style.display = 'inline-flex';
                this.stopBtn.style.display = 'none';
            }
        } catch (error) {
            console.error('Error:', error);
            this.showError('Network error. Please try again.');
            this.speakBtn.innerHTML = '<i class="fas fa-volume-up"></i><span>Speak Response</span>';
            this.speakBtn.disabled = false;
            this.speakBtn.style.display = 'inline-flex';
            this.stopBtn.style.display = 'none';
        }
    }

    stopSpeaking() {
        // Stop browser speech synthesis
        if (this.currentUtterance && 'speechSynthesis' in window) {
            speechSynthesis.cancel();
            this.currentUtterance = null;
        }
        
        // Reset button states
        this.speakBtn.innerHTML = '<i class="fas fa-volume-up"></i><span>Speak Response</span>';
        this.speakBtn.disabled = false;
        this.speakBtn.style.display = 'inline-flex';
        this.stopBtn.style.display = 'none';
    }

    clearResponse() {
        // Stop any ongoing speech
        this.stopSpeaking();
        
        this.responseContainer.innerHTML = `
            <div class="welcome-message">
                <i class="fas fa-comments"></i>
                <h3>Welcome!</h3>
                <p>I'm your AI assistant. You can ask me questions about artificial intelligence, machine learning, and related topics.</p>
                <p>Try asking: "What is artificial intelligence?" or click the microphone to speak!</p>
            </div>
        `;
        this.confidenceMeter.style.display = 'none';
        this.speakBtn.style.display = 'none';
        this.stopBtn.style.display = 'none';
    }

    async clearConversation() {
        try {
            const response = await fetch('/clear_conversation', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            const data = await response.json();

            if (data.success) {
                this.showTopicChangeMessage('Conversation history cleared');
                // Clear the current response display
                this.clearResponse();
            } else {
                this.showError(data.error || 'Failed to clear conversation');
            }
        } catch (error) {
            console.error('Error clearing conversation:', error);
            this.showError('Network error. Please try again.');
        }
    }

    showLoading() {
        this.responseContainer.innerHTML = `
            <div style="text-align: center; padding: 40px;">
                <div class="loading"></div>
                <p style="margin-top: 15px; color: #666;">Processing your request...</p>
            </div>
        `;
        this.confidenceMeter.style.display = 'none';
        this.speakBtn.style.display = 'none';
    }

    showError(message) {
        this.responseContainer.innerHTML = `
            <div style="color: #ff4757; text-align: center; padding: 20px;">
                <i class="fas fa-exclamation-triangle" style="font-size: 2rem; margin-bottom: 10px;"></i>
                <p>${message}</p>
            </div>
        `;
        this.confidenceMeter.style.display = 'none';
        this.speakBtn.style.display = 'none';
    }

    async loadSampleQuestions() {
        try {
            const response = await fetch('/get_questions');
            const data = await response.json();

            if (data.success && data.questions) {
                this.displaySampleQuestions(data.questions.slice(0, 6)); // Show first 6 questions
            }
        } catch (error) {
            console.error('Error loading questions:', error);
        }
    }

    async changeTopic() {
        const selectedTopic = this.topicSelect.value;
        if (selectedTopic === this.currentTopic) return;

        try {
            const response = await fetch('/set_topic', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ topic: selectedTopic })
            });

            const data = await response.json();

            if (data.success) {
                this.currentTopic = selectedTopic;
                this.displaySampleQuestions(data.questions.slice(0, 6));
                this.updateWelcomeMessage(data.topic_name);
                
                // Show success message
                this.showTopicChangeMessage(`Switched to ${data.topic_name}`);
            } else {
                this.showError(data.error || 'Failed to change topic');
            }
        } catch (error) {
            console.error('Error changing topic:', error);
            this.showError('Network error. Please try again.');
        }
    }

    updateWelcomeMessage(topicName) {
        const welcomeMessages = {
            'Learn about AI': 'I can help you learn about artificial intelligence, machine learning, and related topics.',
            'Learn Cooking': 'I can help you with cooking techniques, recipes, and kitchen tips.',
            'Health & Wellness': 'I can help you with health advice, fitness tips, and wellness information.'
        };

        const message = welcomeMessages[topicName] || 'I can help you with questions on various topics.';
        
        // Update the welcome message in the response container if it's showing the default message
        const welcomeMessage = this.responseContainer.querySelector('.welcome-message p');
        if (welcomeMessage && welcomeMessage.textContent.includes('I can help you with questions')) {
            welcomeMessage.textContent = message;
        }
    }

    showTopicChangeMessage(message) {
        // Create a temporary success message
        const successDiv = document.createElement('div');
        successDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: linear-gradient(45deg, #2ed573, #1e90ff);
            color: white;
            padding: 15px 20px;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            z-index: 1000;
            font-weight: 500;
        `;
        successDiv.textContent = message;
        
        document.body.appendChild(successDiv);
        
        // Remove after 3 seconds
        setTimeout(() => {
            if (successDiv.parentNode) {
                successDiv.parentNode.removeChild(successDiv);
            }
        }, 3000);
    }

    async changeLanguage() {
        const selectedLanguage = this.languageSelect.value;
        if (selectedLanguage === this.currentLanguage) return;

        try {
            const response = await fetch('/set_language', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ language: selectedLanguage })
            });

            const data = await response.json();

            if (data.success) {
                this.currentLanguage = selectedLanguage;
                
                // Update questions if provided
                if (data.questions) {
                    this.displaySampleQuestions(data.questions.slice(0, 6));
                }
                
                // Show success message
                this.showTopicChangeMessage(`Switched to ${data.language_name}`);
                
                // Update UI elements based on language
                this.updateUIForLanguage(selectedLanguage);
            } else {
                this.showError(data.error || 'Failed to change language');
            }
        } catch (error) {
            console.error('Error changing language:', error);
            this.showError('Network error. Please try again.');
        }
    }

    updateUIForLanguage(language) {
        // Update placeholder text based on language
        const placeholders = {
            'english': 'Type your question here...',
            'hindi': 'अपना प्रश्न यहाँ टाइप करें...'
        };
        
        const placeholder = placeholders[language] || placeholders['english'];
        this.textInput.placeholder = placeholder;
        
        // Update voice button text based on language
        const voiceButtonTexts = {
            'english': '<i class="fas fa-microphone"></i><span>Voice Input</span>',
            'hindi': '<i class="fas fa-microphone"></i><span>आवाज़ इनपुट</span>'
        };
        
        const voiceButtonText = voiceButtonTexts[language] || voiceButtonTexts['english'];
        this.voiceBtn.innerHTML = voiceButtonText;
        
        // Update clear conversation button text
        const clearConversationTexts = {
            'english': '<i class="fas fa-comments"></i><span>Clear Conversation</span>',
            'hindi': '<i class="fas fa-comments"></i><span>बातचीत साफ़ करें</span>'
        };
        
        const clearConversationText = clearConversationTexts[language] || clearConversationTexts['english'];
        this.clearConversationBtn.innerHTML = clearConversationText;
        
        // Update welcome message
        this.updateWelcomeMessageForLanguage(language);
    }

    updateWelcomeMessageForLanguage(language) {
        const welcomeMessages = {
            'english': {
                'Learn about AI': 'I can help you learn about artificial intelligence, machine learning, and related topics.',
                'Learn Cooking': 'I can help you with cooking techniques, recipes, and kitchen tips.',
                'Health & Wellness': 'I can help you with health advice, fitness tips, and wellness information.'
            },
            'hindi': {
                'Learn about AI': 'मैं आपको कृत्रिम बुद्धिमत्ता, मशीन लर्निंग और संबंधित विषयों के बारे में सीखने में मदद कर सकता हूं।',
                'Learn Cooking': 'मैं आपको खाना पकाने की तकनीकों, व्यंजनों और रसोई के सुझावों में मदद कर सकता हूं।',
                'Health & Wellness': 'मैं आपको स्वास्थ्य सलाह, फिटनेस सुझाव और कल्याण जानकारी में मदद कर सकता हूं।'
            }
        };
        
        const topicName = this.topicSelect.options[this.topicSelect.selectedIndex].text;
        const message = welcomeMessages[language]?.[topicName] || welcomeMessages['english'][topicName];
        
        // Update the welcome message in the response container if it's showing the default message
        const welcomeMessage = this.responseContainer.querySelector('.welcome-message p');
        if (welcomeMessage && welcomeMessage.textContent.includes('I can help you')) {
            welcomeMessage.textContent = message;
        }
    }

    displaySampleQuestions(questions) {
        this.questionsGrid.innerHTML = questions.map(question => `
            <div class="question-item" onclick="voiceAgent.selectSampleQuestion('${question.replace(/'/g, "\\'")}')">
                <i class="fas fa-question-circle"></i>
                ${question}
            </div>
        `).join('');
    }

    selectSampleQuestion(question) {
        this.textInput.value = question;
        this.sendTextQuery();
    }
}

// Initialize the voice agent when the page loads
document.addEventListener('DOMContentLoaded', () => {
    window.voiceAgent = new VoiceAgent();
});

// Handle page visibility change to stop recording if user switches tabs
document.addEventListener('visibilitychange', () => {
    if (document.hidden && window.voiceAgent && window.voiceAgent.isRecording) {
        window.voiceAgent.stopRecording();
    }
});
