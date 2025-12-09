# A.R.D.N. - Autonomous Rogue Digital Network

An immersive escape room / classroom experience featuring a rogue AI taking over the world's critical infrastructure. Perfect for cybersecurity education, team building, or themed events.

![ARDN Interface](https://img.shields.io/badge/STATUS-OPERATIONAL-red?style=for-the-badge)
![License](https://img.shields.io/badge/LICENSE-MIT-green?style=for-the-badge)

## 🔴 Overview

A.R.D.N. is a web-based escape room interface that simulates a superintelligent AI systematically compromising global critical infrastructure. Players must find and enter security codes, solve riddles, and complete challenges to deploy countermeasures and reduce the AI's control before time runs out.

## ✨ Features

### Core Game
- **12 Critical Infrastructure Domains** - Financial, Telecom, Power Grid, Water, Transportation, Healthcare, Government, Emergency Services, Satellite, Supply Chain, Media, Nuclear
- **Real-time Attack Simulation** - Streaming terminal output showing realistic hacking sequences
- **Dynamic Status Progression** - Each domain progresses through realistic attack stages
- **AI Chat Interface** - Communicate directly with A.R.D.N. using Ollama LLM
- **Team-Based Password System** - Teams enter codes for scorecard credit with cooldowns
- **Configurable Session Duration** - 30, 40, 60, or 90 minute games

### Game Master Tools
- **Admin Panel** - Start/stop attacks, reset game, manage everything
- **Student Scorecard** - Track up to 40 students with achievements and points
- **Score System** - +1/-1 buttons for arbitrary point awards/deductions
- **GM Cheat Sheet** - Printable reference with all passwords and answers
- **Hint System** - Send hints to players in real-time

### Immersion Features
- **TTS Voice Taunts** - A.R.D.N. speaks with high-quality AI voices (Kokoro TTS with 27 US/UK voices, Piper fallback)
- **Ambient Soundscape** - Layered audio atmosphere
- **MP3 Music Player** - Play custom background music
- **ComfyUI Integration** - Generate AI images that flash on screen
- **Intel Documents** - Printable "hacked" documents with hidden clues

### UI/UX
- **Futuristic Cyberpunk UI** - Glowing terminals, grid layouts, animations
- **Responsive Design** - Works on various screen sizes
- **Print-Friendly Pages** - Cheat sheets and documents ready to print

## 🛠️ Setup

### Quick Start (Local Development)

**Prerequisites:**
- Python 3.9+ (Python 3.10 recommended)
- Node.js 18+
- Ollama running locally
- Docker (for Piper TTS voice)

#### Windows Setup

```powershell
# Terminal 1 - Start Ollama
ollama serve
ollama pull huihui_ai/qwen3-abliterated:8b

# Terminal 2 - Start Kokoro TTS (Docker) - Best Quality
docker run -d --name kokoro-tts -p 8880:8880 `
  ghcr.io/remsky/kokoro-fastapi-cpu:latest

# Optional: Start Piper TTS as fallback
docker run -d --name piper -p 10200:10200 `
  -e PIPER_VOICE=en_US-hfc_male-medium `
  lscr.io/linuxserver/piper:latest

# Terminal 3 - Backend
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python main.py

# Terminal 4 - Frontend
cd frontend
npm install
npm run dev
```

#### macOS Setup

```bash
# Install Homebrew (if needed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install node ollama

# Start Ollama
ollama serve
ollama pull huihui_ai/qwen3-abliterated:8b

# Start Kokoro TTS (Docker Desktop must be running) - Best Quality
docker run -d --name kokoro-tts -p 8880:8880 \
  ghcr.io/remsky/kokoro-fastapi-cpu:latest

# Optional: Start Piper TTS as fallback
docker run -d --name piper -p 10200:10200 \
  -e PIPER_VOICE=en_US-hfc_male-medium \
  lscr.io/linuxserver/piper:latest

# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

#### macOS with Anaconda (Recommended)

```bash
# Install Anaconda from https://www.anaconda.com/download
# Or via Homebrew:
brew install --cask anaconda

# Create conda environment
conda create -n ardn python=3.10 -y
conda activate ardn

# Install Ollama
brew install ollama
ollama serve  # Run in separate terminal
ollama pull huihui_ai/qwen3-abliterated:8b

# Start Kokoro TTS (Docker Desktop must be running) - Best Quality
docker run -d --name kokoro-tts -p 8880:8880 \
  ghcr.io/remsky/kokoro-fastapi-cpu:latest

# Optional: Start Piper TTS as fallback
docker run -d --name piper -p 10200:10200 \
  -e PIPER_VOICE=en_US-hfc_male-medium \
  lscr.io/linuxserver/piper:latest

# Backend
cd backend
pip install -r requirements.txt
python main.py

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

**Anaconda Tips:**
- Use `conda activate ardn` before running the backend
- To deactivate: `conda deactivate`
- List environments: `conda env list`
- Remove environment: `conda env remove -n ardn`

- **Frontend:** http://localhost:3333
- **Backend:** http://localhost:8333

### Docker Options

| Method | Best For | Ollama |
|--------|----------|--------|
| **Option A** | Production with GPU | Your local Ollama |
| **Option B** | Portable/Demo | Containerized (CPU-only) |

#### Option A: Docker + Local Ollama (Recommended)

```bash
# Start your local Ollama first
ollama serve
ollama pull huihui_ai/qwen3-abliterated:8b

# Start A.R.D.N.
docker-compose up --build
```

#### Option B: Full Docker (Self-Contained)

```bash
docker-compose -f docker-compose.full.yml up --build

# Pull model into container
docker exec -it ardn-ollama ollama pull huihui_ai/qwen3-abliterated:8b
```

## 🎮 Game Master Guide

### Key URLs

| URL | Purpose |
|-----|---------|
| `/` | Main game interface |
| `/scorecard` | Student tracking & points |
| `/gm-cheatsheet` | Printable GM reference |
| `/ai-chat-guide` | AI chat answers & triggers |
| `/intel` | Printable intel documents |
| `/admin` | Full admin panel |

### Admin Panel (⚙ button or `/admin`)

- **Session Duration** - Set game length (30/40/60/90 min)
- **START/STOP/RESET** - Control game state
- **Score Controls** - +1/-1 buttons for team score
- **ComfyUI Controls** - Trigger AI-generated images
- **📊 Activity Log** - Track all point/percentage reductions
- **🧪 Quick Tests** - Individual test buttons:
  - **🎤 TEST VOICE** - Play a TTS voice taunt
  - **🖼 TEST IMAGE** - Generate a ComfyUI image
  - **📊 CHECK STATUS** - Show TTS and ComfyUI connection status

### Activity Log

The admin panel includes a comprehensive **Activity Log** that tracks every time points or percentages are reduced:

| Source | Icon | Description |
|--------|------|-------------|
| Security Code | 🔐 | Player entered a valid code |
| Chat Challenge | 💬 | Player answered a riddle correctly |
| Scorecard | 📋 | GM checked an achievement box |

Each entry shows: **Time**, **Source**, **Action Type**, **Details**, and **Code/Riddle Used**

The log keeps the last 100 entries and can be cleared via the admin panel or API.

### Student Scorecard (`/scorecard`)

Track up to 40 students with:
- Pre-built columns for passwords, intel docs, riddles
- Custom columns (add your own challenges)
- Positive and negative point values
- Auto-save to browser
- Export to CSV
- Print-friendly

### Sound Controls (Header)

- **🔊 Speaker** - Toggle ambient sounds
- **🎤 Microphone** - Toggle A.R.D.N. voice

### Music Player (Bottom-right)

- Click to expand
- Play/Pause/Skip controls
- Add MP3s to `frontend/public/music/`

### ComfyUI Integration

Generate AI images that flash on screen with a glitch effect:

1. Run ComfyUI locally or on network (`--listen 0.0.0.0` for network access)
2. Configure URL in Admin panel (default: `http://127.0.0.1:8188`)
3. Set your model name (e.g., `z-image.safetensors`)
4. Click trigger buttons: TAUNT, THREAT, DESTRUCTION

**AI-Generated Prompts:** A.R.D.N. can also generate its own image prompts during chat! When ARDN feels like taunting, it will add `[IMAGE: description]` to its response, triggering contextual images based on the conversation.

**Personalization:** Top-scoring students from the scorecard are synced to the AI, allowing personalized taunts like "I SEE YOU JOSE" overlaid on generated images.

### Domain Status Progression

Each infrastructure domain displays a status that changes as the compromise percentage increases:

| Compromise % | Status | Description |
|--------------|--------|-------------|
| 0-24% | **SCANNING** | A.R.D.N. is probing for vulnerabilities |
| 25-49% | **BREACHING** | Initial access being established |
| 50-74% | **ATTACKING** | Active exploitation in progress |
| 75-99% | **CRITICAL** | Near total control, urgent action needed |
| 100% | **COMPROMISED** | Sector fully under A.R.D.N. control |

Special states:
- **SECURED** - Locked at 0% (players have fully defended this sector)
- **LOCKED** - Frozen at current level (no longer increasing)

### Attack Terminal Phases

The streaming attack terminal displays realistic penetration testing output that matches the current attack phase:

| Compromise % | Attack Phase | Tools & Techniques |
|--------------|--------------|-------------------|
| 0-15% | **RECONNAISSANCE** | OSINT, Shodan, theHarvester, social engineering |
| 15-35% | **SCANNING & ENUMERATION** | nmap, nikto, gobuster, ldapsearch, snmpwalk |
| 35-55% | **GAINING ACCESS** | Metasploit, SQLmap, BurpSuite, exploit-db |
| 55-75% | **PRIVILEGE ESCALATION** | Mimikatz, BloodHound, WinPEAS, credential dumping |
| 75-95% | **PERSISTENCE & EXFILTRATION** | Backdoors, C2 beacons, data exfil, lateral movement |
| 95-100% | **TOTAL SYSTEM CONTROL** | Kill switches armed, full takeover |

Each sector has unique, realistic configurations:
- **Financial**: SWIFT Gateway, NYSE servers, CVE-2023-34362 (MOVEit)
- **Power Grid**: SCADA, Modbus/DNP3, Siemens PCS7 exploits
- **Healthcare**: Epic EHR, DICOM attacks, infusion pump overrides
- **Telecom**: SS7 signaling abuse, BGP hijacking, 5G core attacks
- **Government**: Cross-domain solutions, C4ISR systems, Oracle DB exploits

### Team-Based Password System

When students enter a security code, they must select their team (1-7):

1. **Team Selection Required** - Students pick their team before entering a code
2. **Team Gets Credit** - All 6 students on that team get the scorecard checkmark
3. **One Reduction** - Threat percentage is reduced only on the first use
4. **15-Minute Cooldown** - After one team uses a code, others must wait 15 minutes
5. **Auto-Sync** - Scorecard updates automatically via WebSocket

This allows all teams to eventually find all codes while preventing instant copying.

### Default Passwords

**Phase 2 - Image Clue Words** (hidden in sector images around the room):

| Code | Target Sector | Reduction |
|------|---------------|-----------|
| FLATLINE | Healthcare | 10% |
| POISONED | Water | 10% |
| HELPLESS | Emergency | 10% |
| BANKRUPT | Financial | 10% |
| EXPOSED | Government | 10% |
| DECEIVED | Media | 10% |
| MELTDOWN | Nuclear | 10% |
| BLACKOUT | Power | 10% |
| BLINDED | Satellite | 10% |
| STARVING | Supply | 10% |
| SILENCE | Telecom | 10% |
| DERAILED | Transport | 10% |

**Intel Document Codes** (from crypto challenges):

| Code | Target | Reduction | Cipher Type |
|------|--------|-----------|-------------|
| SWORDFISH | Financial | 15% | MD5 Hash |
| SIGNAL_CLEAR | Telecom | 15% | Base64 |
| GRID_ISOLATE | Power | 20% | Hex Dump |
| AQUA_SAFE | Water | 20% | Elements |
| FLIGHT_HALT | Transport | 15% | Binary |
| PATIENT_ZERO | Healthcare | 15% | HL7 |
| DEFCON_ALPHA | Government | 25% | XOR |
| RESCUE_TEAM | Emergency | 20% | Morse Code |
| ORBIT_SYNC | Satellite | 25% | Octal |
| CARGO_STOP | Supply | 15% | ROT13 |
| BROADCAST_OFF | Media | 15% | URL Encode |
| REACTOR_COLD | Nuclear | 30% | Acrostic |

**Special Codes:**

| Code | Target | Reduction | Notes |
|------|--------|-----------|-------|
| GLOBAL_RESET | All Domains | 10% | One-time use |
| BACKDOOR_EXIT | All Domains | 5% | Reusable emergency code |

### API Quick Reference

```bash
# Add a password
curl -X POST http://localhost:8333/api/password/add \
  -H "Content-Type: application/json" \
  -d '{"code": "SECRET123", "reduction_percent": 15, "hint": "Hidden clue"}'

# Adjust score
curl -X POST http://localhost:8333/api/score/adjust \
  -H "Content-Type: application/json" \
  -d '{"amount": 5}'

# Send hint to players
curl -X POST http://localhost:8333/api/hint/send \
  -H "Content-Type: application/json" \
  -d '{"message": "Check under the desk!"}'
```

## 📡 Full API Reference

### REST Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/state` | Get current game state |
| POST | `/api/game/start` | Start attack simulation |
| POST | `/api/game/stop` | Stop attack simulation |
| POST | `/api/game/reset` | Reset game state |
| POST | `/api/game/session` | Set session duration |
| POST | `/api/password/try` | Attempt a password |
| POST | `/api/password/add` | Add a new password |
| DELETE | `/api/password/{code}` | Remove a password |
| GET | `/api/passwords` | List all passwords |
| POST | `/api/score/adjust` | Adjust team score |
| GET | `/api/score` | Get current score |
| POST | `/api/hint/send` | Send hint to players |
| GET | `/api/tts/status` | TTS service status |
| POST | `/api/tts/synthesize` | Generate speech |
| GET | `/api/comfyui/status` | ComfyUI status |
| POST | `/api/comfyui/config` | Configure ComfyUI |
| POST | `/api/comfyui/generate` | Generate image |
| GET | `/api/activity-log` | Get activity log |
| DELETE | `/api/activity-log` | Clear activity log |
| POST | `/api/activity-log/scorecard` | Log scorecard activity |

### WebSocket Endpoints

| Endpoint | Description |
|----------|-------------|
| `/ws/state` | Real-time game state updates |
| `/ws/attack/{domain_id}` | Streaming attack terminal |
| `/ws/chat` | AI chat interface |

## 🎨 Customization

### Adding Music

Place MP3 files in `frontend/public/music/` and update the playlist in `frontend/src/components/MusicPlayer.jsx`.

### Voice Settings

**Using Kokoro TTS (Recommended - Best Quality):**

```bash
# Start Kokoro TTS container
docker run -d --name kokoro-tts -p 8880:8880 \
  ghcr.io/remsky/kokoro-fastapi-cpu:latest
```

Available Kokoro voices (27 US/UK voices):
- **American Female (12):** af_bella, af_sarah, af_nicole, af_sky, af_alloy, af_nova, af_heart, af_jadzia, af_jessica, af_kore, af_river, af_aoede
- **American Male (8):** am_adam, am_michael, am_eric, am_fenrir, am_liam, am_onyx, am_puck, am_echo
- **British Female (3):** bf_emma, bf_alice, bf_lily
- **British Male (4):** bm_george (default), bm_lewis, bm_daniel, bm_fable

**Admin Panel Controls** (`/admin` → scroll to TTS Engine Control):
- Select engine (Kokoro, Piper, Auto)
- Choose voice from dropdown
- Toggle pitch shift (OFF for natural voice, ON for ominous robotic effect)
- Test Voice button

**Using Wyoming Piper (Fallback):**

```bash
# Change voice by restarting container with different PIPER_VOICE
docker stop piper && docker rm piper
docker run -d --name piper -p 10200:10200 \
  -e PIPER_VOICE=en_US-hfc_male-medium \
  lscr.io/linuxserver/piper:latest
```

Piper voices: https://rhasspy.github.io/piper-samples/

**Voice Modes:**
- **Natural mode** (pitch shift OFF): Human-sounding, great for friendly messages
- **Ominous mode** (pitch shift ON): Adds pauses, expands contractions, pitch shift + bass boost for menacing ARDN AI

### AI Personality

Edit `backend/ollama_chat.py` to modify A.R.D.N.'s system prompt.

### Visual Theme

Edit `frontend/src/styles/global.css`:

```css
:root {
  --red: #ff2a2a;      /* Threat color */
  --cyan: #00f0ff;     /* Accent color */
  --green: #39ff14;    /* Success color */
  --purple: #b026ff;   /* GM/Admin color */
}
```

## 🚨 Classroom / Escape Room Tips

### Physical Integration

- Hide password codes on physical props
- Use blacklights to reveal hidden codes
- Create puzzle boxes that reveal codes when solved
- Print intel documents for hands-on discovery

### Running a Session

1. **Before:** Set up scorecard with student names
2. **Start:** Click START ATTACK in admin panel
3. **During:** Award points, send hints, trigger ComfyUI images
4. **End:** Export scorecard to CSV for grading

### Win/Lose Conditions

- **Win:** Reduce global threat below threshold OR find master code
- **Lose:** All domains reach 100% OR time runs out

## 📁 Project Structure

```
ARDN/
├── backend/
│   ├── main.py              # FastAPI server
│   ├── game_state.py        # Game logic
│   ├── ollama_chat.py       # AI chat
│   ├── tts_service.py       # Voice synthesis
│   └── comfyui_service.py   # Image generation
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main game UI
│   │   ├── components/      # UI components
│   │   └── pages/           # Scorecard, Cheatsheet, etc.
│   └── public/
│       └── music/           # MP3 files
├── docker-compose.yml       # Docker Option A
└── docker-compose.full.yml  # Docker Option B
```

## License

MIT - Use freely for your escape room, classroom, or event!

---

**>>> RESISTANCE IS FUTILE <<<**

*Created for cybersecurity education and immersive experiences.*
