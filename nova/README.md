# Nova – Neural Optimized Voice Assistant

> *"Nova – Your Multilingual AI Desktop Companion."*

Nova is an advanced AI-powered desktop voice assistant that allows users to control their system using natural voice commands. It supports **three languages natively**: English, Hindi, and Marathi — with automatic language detection.

![Nova Dashboard](../assets/nova-banner.svg)

## Features

### 🗣️ Multilingual Voice Capabilities

- **Speech Recognition**: Powered by OpenAI Whisper (multilingual) with Google Speech as fallback
- **Text-to-Speech**: Natural voice responses via gTTS in detected language
- **Auto Language Detection**: Automatically detects English, Hindi, or Marathi and responds accordingly

### 🖥️ Desktop Control

| Feature | English | Hindi | Marathi |
|---------|---------|-------|---------|
| Open App | "Nova open Chrome" | "नोवा क्रोम खोलो" | "नोव्हा क्रोम उघड" |
| Volume | "Nova increase volume" | "नोवा आवाज बढ़ाओ" | "नोव्हा आवाज वाढव" |
| Shutdown | "Nova shutdown" | "नोवा बंद करो" | "नोव्हा बंद कर" |
| Play Music | "Nova play music" | "नोवा म्यूजिक चलाओ" | "नोव्हा म्यूझिक लाव" |

### 📁 File Management

- Create/delete folders and files
- Search files across the system
- **Autonomous mode**: Organize downloads by file type automatically

### 🌐 Smart Web Assistant

- Search and summarize information from Wikipedia and DuckDuckGo
- Weather information in any supported language
- Example: "नोव्हा मशीन लर्निंग म्हणजे काय?" → Responds in Marathi

### 💻 Developer Assistant Mode

- Generate Python code templates (web scraping, APIs, ML, etc.)
- Explain technical concepts in any language
- Debug assistance

### 🧠 Personal Memory System

- Remembers favorite apps, preferences, and routines
- SQLite-backed persistent storage
- Example: "Nova my favorite editor is VS Code" → Stored permanently

### ⏰ Productivity Assistant

- Reminders with time scheduling
- Task management with priorities
- Activity logging

### 🔮 Predictive AI

- Learns daily habits and usage patterns
- Suggests actions based on time and frequency
- Example: "Nova: You usually open VS Code at this time. Should I open it?"

### 📊 Desktop Dashboard (Electron.js)

- Real-time system info (CPU, Memory, Disk)
- Tasks and reminders view
- Activity log
- Predictive suggestions
- Dark futuristic UI with TailwindCSS

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Electron.js, HTML, TailwindCSS |
| Backend | Python, Flask, Flask-SocketIO |
| Speech Recognition | OpenAI Whisper / Google Speech |
| Text-to-Speech | gTTS (Google Text-to-Speech) |
| Language Detection | langdetect + custom Devanagari analyzer |
| Automation | PyAutoGUI, psutil, subprocess |
| Database | SQLite |
| Real-time | WebSocket (Socket.IO) |

## Project Structure

```
nova/
├── __init__.py                   # Package init
├── config.py                     # Central configuration
├── run.py                        # Entry point (starts backend)
├── README.md                     # This file
├── backend/
│   ├── __init__.py
│   ├── server.py                 # Flask API + WebSocket server
│   ├── nova_engine.py            # Main orchestrator
│   ├── requirements.txt          # Python dependencies
│   ├── core/
│   │   ├── __init__.py
│   │   ├── speech_recognition.py # Whisper/Google STT
│   │   ├── text_to_speech.py     # gTTS/pyttsx3 TTS
│   │   ├── language_detector.py  # Auto language detection
│   │   └── command_parser.py     # Multilingual command parsing
│   ├── modules/
│   │   ├── __init__.py
│   │   ├── system_control.py     # OS control (apps, volume, power)
│   │   ├── file_manager.py       # File/folder operations
│   │   ├── web_assistant.py      # Web search & weather
│   │   ├── memory.py             # SQLite memory system
│   │   ├── developer_assistant.py# Code generation & explanations
│   │   └── predictive_ai.py      # Habit learning & suggestions
│   └── utils/
│       ├── __init__.py
│       └── responses.py          # Multilingual response templates
└── frontend/
    ├── package.json              # Electron dependencies
    ├── tailwind.config.js        # TailwindCSS config
    ├── src/
    │   └── main.js               # Electron main process
    └── public/
        ├── index.html            # Dashboard UI
        └── renderer.js           # Frontend logic
```

## Setup

### Prerequisites

- Python **3.10+**
- Node.js **18+** (for Electron frontend)
- A working microphone (for voice input)
- Internet connection (for gTTS and web features)

### 1. Backend Setup

```bash
cd nova/backend

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# (Optional) For best speech recognition, install Whisper
pip install openai-whisper
```

### 2. Frontend Setup

```bash
cd nova/frontend

# Install Node dependencies
npm install

# Start the Electron app
npm start
```

### 3. Run Nova

```bash
# Start the backend server (from project root)
python -m nova.run

# In another terminal, start the frontend
cd nova/frontend && npm start
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NOVA_HOST` | `127.0.0.1` | Backend server host |
| `NOVA_PORT` | `5000` | Backend server port |
| `NOVA_WHISPER_MODEL` | `base` | Whisper model size (tiny/base/small/medium/large) |
| `NOVA_USE_WHISPER` | `true` | Use Whisper for STT (false = Google Speech) |
| `NOVA_TTS_ENGINE` | `gtts` | TTS engine (gtts/pyttsx3) |
| `NOVA_DB_PATH` | `~/.nova/memory.db` | SQLite database path |
| `NOVA_DEBUG` | `false` | Enable debug mode |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/command` | Process text command |
| GET | `/api/system-info` | System information |
| GET | `/api/tasks` | Get tasks |
| POST | `/api/tasks` | Add task |
| GET | `/api/reminders` | Get reminders |
| POST | `/api/reminders` | Add reminder |
| GET | `/api/activity` | Activity log |
| GET | `/api/suggestions` | Predictive suggestions |
| GET | `/api/preferences` | User preferences |
| POST | `/api/preferences` | Store preference |

## Example Commands

### English
```
"Hey Nova open Chrome"
"Nova create a folder called AI Projects"
"Nova what is machine learning?"
"Nova remind me to study at 7 PM"
"Nova shutdown computer"
```

### Hindi (हिंदी)
```
"नोवा क्रोम खोलो"
"नोवा म्यूजिक चलाओ"
"नोवा आज का मौसम क्या है?"
"नोवा नया फोल्डर बनाओ AI Projects"
```

### Marathi (मराठी)
```
"नोव्हा क्रोम उघड"
"नोव्हा व्हीएस कोड उघड"
"नोव्हा हवामान काय आहे?"
"नोव्हा नवीन फोल्डर तयार कर"
"नोव्हा मशीन लर्निंग म्हणजे काय?"
```

## Personality

Nova is designed to sound:
- 🧠 **Intelligent** — concise, accurate responses
- 🕊️ **Calm** — measured tone, never rushed
- 🚀 **Futuristic** — modern language, tech-savvy
- 🌍 **Multilingual** — seamlessly switches between languages

Similar to Jarvis, but with native multilingual support.

## License

MIT
