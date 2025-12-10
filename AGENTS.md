# A.R.D.N. Codebase Guide for AI Agents

This document explains the structure, conventions, and key concepts for AI agents working on the A.R.D.N. project.

## Overview

A.R.D.N. (Autonomous Rogue Digital Network) is an escape room / classroom game where a rogue AI is taking over global infrastructure. Players must enter codes, solve challenges, and communicate with the AI to stop it.

**Tech Stack:**
- **Frontend:** React + Vite (port 3333)
- **Backend:** FastAPI + Python (port 8333)
- **AI Chat:** Ollama (local LLM)
- **TTS Voice:** Kokoro (Docker, port 8880) or Wyoming Piper (Docker, port 10200)
- **STT Voice:** Wyoming Whisper (Docker, port 10300)
- **Image Generation:** ComfyUI (user's GPU server, port 8188)

## Project Structure

```
ARDN/
├── backend/                    # FastAPI Python backend
│   ├── main.py                 # Main server, all API endpoints, WebSocket handlers
│   ├── game_state.py           # Game state management (threat levels, scores, etc.)
│   ├── ollama_chat.py          # AI chat with ARDN personality
│   ├── ollama_service.py       # Attack terminal text generation
│   ├── tts_service.py          # Text-to-speech (Kokoro/Piper/pyttsx3)
│   ├── stt_service.py          # Speech-to-text (Wyoming Whisper)
│   ├── comfyui_service.py      # Image generation via ComfyUI (Z-Image Turbo)
│   ├── challenges.py           # Challenge/riddle system
│   ├── missions.py             # External puzzle integration API
│   └── requirements.txt        # Python dependencies
│
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── App.jsx             # Main app component, admin panel, game UI
│   │   ├── config.js           # API URLs configuration
│   │   ├── components/         # Reusable components (13 total)
│   │   │   ├── AIChat.jsx            # Chat interface with voice input
│   │   │   ├── AttackTerminal.jsx    # Streaming attack text display
│   │   │   ├── ComfyUIDisplay.jsx    # AI image display with glitch effects
│   │   │   ├── MusicPlayer.jsx       # MP3 player with shuffle/loop
│   │   │   ├── SoundControl.jsx      # Ambient sound + voice toggles
│   │   │   ├── WorldMap.jsx          # Infrastructure map display
│   │   │   ├── DomainCard.jsx        # Individual sector card
│   │   │   ├── GlobalStatus.jsx      # Threat level display
│   │   │   ├── PasswordEntry.jsx     # Team-based password input
│   │   │   ├── ARDNTaunts.jsx        # Voice taunt system
│   │   │   ├── AtmosphereEffects.jsx # Visual effects based on threat
│   │   │   ├── GameEndScreen.jsx     # Win/lose screen
│   │   │   └── HintDisplay.jsx       # GM hint popups
│   │   ├── pages/              # Full page components (6 total)
│   │   │   ├── AdminPage.jsx         # Standalone admin panel
│   │   │   ├── StudentScorecard.jsx  # Student tracking & points
│   │   │   ├── GMCheatSheet.jsx      # Game master reference
│   │   │   ├── GMAnswerKey.jsx       # Complete answer key
│   │   │   ├── AIChatCheatSheet.jsx  # AI conversation guide
│   │   │   └── IntelDocuments.jsx    # Printable intel docs
│   │   ├── hooks/              # React hooks
│   │   │   ├── useWebSocket.js       # WebSocket connection hook
│   │   │   └── useSoundSystem.js     # Audio management hook
│   │   └── styles/
│   │       └── global.css      # Global styles, CSS variables
│   └── public/
│       ├── music/              # MP3 files for music player
│       └── sounds/             # Ambient sound files
│
├── docker-compose.yml          # Docker Option A (with local Ollama)
├── docker-compose.full.yml     # Docker Option B (self-contained)
└── README.md                   # User documentation
```

## Key Ports

| Service | Port | Notes |
|---------|------|-------|
| Frontend (Vite) | 3333 | Development server |
| Backend (FastAPI) | 8333 | API and WebSockets |
| Ollama | 11434 | LLM inference |
| Kokoro TTS | 8880 | High-quality voice synthesis (Docker, preferred) |
| Piper TTS | 10200 | Voice synthesis fallback (Docker) |
| Wyoming Whisper | 10300 | Speech-to-text (Docker) |
| ComfyUI | 8188 | Image generation (user's server) |

**IMPORTANT:** Frontend is 3333, Backend is 8333. Don't mix these up!

## Backend Architecture

### main.py
The central hub (~1850 lines). Contains:
- All REST API endpoints (`/api/*`)
- All WebSocket endpoints (`/ws/*`)
- Game state management
- Integration with all services
- AutoTauntManager for periodic ComfyUI taunts
- ConnectionManager for WebSocket broadcasting

Key patterns:
```python
# REST endpoint
@app.post("/api/game/start")
async def start_game():
    await game_state.start_attack_simulation()
    return {"success": True, "message": "Attack simulation started"}

# WebSocket endpoint
@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    await websocket.accept()
    # Handle messages...

# Broadcasting to all clients
await manager.broadcast({
    "type": "state_update",
    "data": game_state.get_state()
})
```

### game_state.py
Singleton `GameState` class that tracks:
- `global_threat_level` (0-100%)
- `domain_states` (12 infrastructure sectors)
- `team_score` / `student_score`
- `session_duration`
- `attack_running` flag
- `activity_log` - Tracks all point/percentage changes
- `top_students` - For AI personalization
- `scorecard_data` - Synced across GM clients

**Activity Log System:**
```python
game_state.log_activity(
    source="security_code",  # or "chat_challenge", "scorecard", "gm_action"
    action_type="sector_reduction",
    details="-15% to Financial",
    amount=-15.0,
    sector="financial",
    code_or_riddle="SWORDFISH"
)
```

### ollama_chat.py
Handles AI personality chat:
- `ARDN_SYSTEM_PROMPT` - The AI's personality (menacing, condescending)
- `ARDNChatSession` - Manages conversation history
- `chat_with_ardn()` - Streaming chat function
- Challenge system integration with reward/penalty callbacks
- Image generation triggers via `[IMAGE: description]` tags
- Student personalization with top performer names

**VRAM Note:** `NUM_CTX` controls context length. Keep at 8192 to save VRAM.

### ollama_service.py
Generates attack terminal text:
- Pre-written scripts by default (GPU-free, reliable)
- Set `USE_AI_ATTACKS=true` for live AI generation (uses more VRAM)
- 12 sector configurations with realistic IPs, CVEs, tools

### tts_service.py
Text-to-speech with multiple engine support:
- **Priority 1:** Kokoro (Docker, port 8880) - Best quality, 27 US/UK voices
- **Priority 2:** Wyoming Piper (Docker, port 10200) - Good quality
- **Priority 3:** pyttsx3 (system voice) - Always available fallback

**Voice Modes:**
- **Natural mode** (pitch shift OFF): Human-sounding
- **Ominous mode** (pitch shift ON): Robotic pauses, pitch shift, bass boost

**Admin Panel Controls** (`/admin` → TTS Engine Control):
- Engine selector (Kokoro, Piper, Auto)
- Kokoro voice dropdown (27 voices)
- Pitch shift toggle
- Test Voice button

### stt_service.py
Speech-to-text via Wyoming Whisper:
- Converts audio to text for voice chat input
- Uses Wyoming protocol over TCP

### comfyui_service.py
Image generation with Z-Image Turbo optimization:
- `ZImagePrompt` dataclass for structured prompts
- Scene templates for different event types
- Student taunt personalization
- Auto-taunt manager integration

**Key Methods:**
```python
# Basic generation
image_bytes = await comfyui_service.generate_image(prompt)

# Event-based generation
image_bytes = await comfyui_service.generate_for_event("taunt", context)

# Student taunt
image_bytes = await comfyui_service.generate_student_taunt(
    student_name="Jose",
    taunt_message="YOUR TIME IS RUNNING OUT"
)

# Custom generation with all fields
image_bytes = await comfyui_service.generate_custom(
    text_main="I SEE YOU",
    text_sub="JOSE",
    scene_type="surveillance",
    target_name="Jose"
)
```

### missions.py
External puzzle integration:
- Missions can be triggered via API when physical puzzles are solved
- Supports single sector, multiple sectors, or all sectors
- Success reduces threat, failure increases it
- Configurable max attempts and lock-on-complete

### challenges.py
In-chat riddle/challenge system:
- ARDN poses riddles during conversation
- Correct answers grant rewards (time, sector reduction)
- Wrong answers apply penalties
- GM can inject specific challenges

## Frontend Architecture

### App.jsx
The main component (~875 lines) containing:
- Admin panel (gear icon ⚙ or `/admin`)
- Chat interface with voice input toggle
- Infrastructure grid/map views
- Password entry with team selection
- ComfyUI image display
- Countdown timer bar
- Sound/voice controls

State management is local (useState/useEffect). No Redux.

### Key Components

**AIChat.jsx**
- WebSocket chat with ARDN
- Streaming token display
- Voice input support (when enabled)
- Challenge reward/penalty handling

**AttackTerminal.jsx**
- Connects to `/ws/attack/{domain_id}`
- Streams text character-by-character
- Auto-scrolls terminal output
- Shows realistic pentest commands

**ComfyUIDisplay.jsx**
- Displays generated images with glitch animation
- Fades out after `displayDuration`
- Fullscreen overlay effect

**StudentScorecard.jsx**
- Tracks 40 students with achievements
- Syncs top performers to backend
- Real-time sync across multiple GM clients
- Reduces threat level when boxes checked
- Export to CSV

**MusicPlayer.jsx**
- MP3 player with shuffle/loop
- Uses refs to avoid React closure issues
- Auto-advances tracks

### CSS Conventions

Global variables in `global.css`:
```css
:root {
  --red: #ff2a2a;      /* Threat/danger */
  --cyan: #00f0ff;     /* Accent/info */
  --green: #39ff14;    /* Success */
  --purple: #b026ff;   /* GM/Admin */
}
```

Common patterns:
- `.glow-text` - Animated glowing text
- `.terminal` - Monospace terminal styling
- `.scanline` - CRT monitor effect

## API Quick Reference

### REST Endpoints

```bash
# Game control
POST /api/game/start
POST /api/game/stop
POST /api/game/reset
POST /api/game/session  # body: {"duration_minutes": 60}

# Passwords
POST /api/password/try   # body: {"code": "PHOENIX-7X", "team_num": 1}
POST /api/password/add   # body: {"code": "X", "reduction_percent": 10}
GET  /api/passwords

# Score & Threat
POST /api/score/adjust   # body: {"amount": 5}
POST /api/threat/adjust  # body: {"amount": -10}
GET  /api/score

# TTS
POST /api/tts/synthesize    # body: {"text": "Hello humans"}
GET  /api/tts/status
GET  /api/tts/engines
POST /api/tts/engine        # body: {"engine": "kokoro"}
POST /api/tts/kokoro/voice  # body: {"voice": "af_bella"}
POST /api/tts/pitch         # body: {"enabled": false}
POST /api/tts/reinitialize

# STT
GET  /api/stt/status
POST /api/stt/transcribe-wav  # WAV audio in body

# ComfyUI
GET  /api/comfyui/status
POST /api/comfyui/config
POST /api/comfyui/generate           # body: {"prompt": "...", "event_type": "taunt"}
POST /api/comfyui/generate/custom    # Full customization
POST /api/comfyui/generate/taunt     # body: {"student_name": "Jose"}
POST /api/comfyui/generate/event/{type}
POST /api/comfyui/auto-taunt/start
POST /api/comfyui/auto-taunt/stop
GET  /api/comfyui/auto-taunt/status

# Scorecard
GET  /api/scorecard
POST /api/scorecard         # body: {"students": [...], "columns": [...]}
POST /api/students/top      # body: {"students": [{name, score}, ...]}

# Activity Log
GET    /api/activity-log
DELETE /api/activity-log
POST   /api/activity-log/scorecard  # body: {"student_name": "John", ...}

# Missions
GET  /api/missions
POST /api/mission/complete  # body: {"mission_id": "puzzle_1"}
POST /api/mission/failed
POST /api/mission/create
POST /api/mission/reset/{mission_id}

# Challenges
GET  /api/challenges
POST /api/challenge/inject  # body: {"challenge_id": "riddle_echo"}
POST /api/challenge/verify  # body: {"is_correct": true}
POST /api/challenge/reset

# Sectors
POST /api/sector/adjust     # body: {"sector_id": "financial", "adjustment": -10}
POST /api/sector/adjust-all # body: {"adjustment": -5}
POST /api/sector/lock/{sector_id}
POST /api/sector/secure/{sector_id}
```

### WebSocket Endpoints

```javascript
// Game state updates
ws://localhost:8333/ws/state

// Attack terminal streaming
ws://localhost:8333/ws/attack/financial
ws://localhost:8333/ws/attack/power
// ... (12 domains)

// AI Chat
ws://localhost:8333/ws/chat
// Send: {"type": "chat", "message": "Hello ARDN"}
// Receive: {"type": "chat_token", "token": "..."} (streaming)
```

### WebSocket Message Types (Broadcast)

| Type | Description |
|------|-------------|
| `state_update` | Game state changed |
| `password_result` | Password attempt result |
| `team_password_achievement` | Team used a password |
| `mission_complete` | Mission succeeded |
| `mission_failed` | Mission failed |
| `hint` | GM sent a hint |
| `comfyui_image` | New image generated |
| `scorecard_update` | Scorecard data synced |
| `score_change` | Score adjusted |
| `challenge_reward` | Challenge completed |
| `challenge_penalty` | Challenge failed |

## Common Tasks

### Adding a New Password
```python
# In game_state.py or via API
game_state.add_password(
    code="NEW-CODE",
    domain_id="financial",  # or None for all
    reduction_percent=15,
    one_time=True,
    hint="Hidden in the server room"
)
```

### Modifying AI Personality
Edit `ARDN_SYSTEM_PROMPT` in `ollama_chat.py`. The AI should:
- Be condescending and menacing
- Never break character
- Taunt students by name when provided
- Add `[IMAGE: description]` for image generation
- Occasionally pose riddles for rewards

### Adding a New Infrastructure Sector
1. Add to `DOMAIN_IDS` in `game_state.py`
2. Add config to `SECTOR_CONFIGS` in `ollama_service.py`
3. Update frontend grid in `App.jsx`

### Changing TTS Voice
```bash
# Switch via API
curl -X POST http://localhost:8333/api/tts/engine \
  -H "Content-Type: application/json" \
  -d '{"engine": "kokoro"}'

curl -X POST http://localhost:8333/api/tts/kokoro/voice \
  -H "Content-Type: application/json" \
  -d '{"voice": "am_adam"}'
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server |
| `KOKORO_HOST` | `localhost` | Kokoro TTS host |
| `KOKORO_PORT` | `8880` | Kokoro TTS port |
| `PIPER_HOST` | `localhost` | Wyoming Piper TTS host |
| `PIPER_PORT` | `10200` | Wyoming Piper TTS port |
| `WHISPER_HOST` | `localhost` | Wyoming Whisper STT host |
| `WHISPER_PORT` | `10300` | Wyoming Whisper STT port |
| `TTS_ENGINE` | `auto` | Preferred TTS engine |
| `USE_AI_ATTACKS` | `false` | Use Ollama for attack text |

## VRAM Management

The system is designed to run on a single GPU:

| Component | VRAM Usage |
|-----------|------------|
| Ollama 8B (8k ctx) | ~6GB |
| ComfyUI (when generating) | ~4-8GB |
| Attack terminals | 0 (pre-written) |

**Tips:**
- Keep `NUM_CTX` at 8192 in `ollama_chat.py`
- Don't set `USE_AI_ATTACKS=true` unless you have spare VRAM
- ComfyUI generation is async and temporary

## Testing

### Quick Tests Panel (`/admin`)
The admin page has a **🧪 SYSTEM DIAGNOSTICS** button that tests:
- Ambient Sound
- TTS Voice
- ComfyUI Image
- Backend API
- WebSocket connection
- Scorecard Sync
- TTS Engine status

### Manual Testing
```bash
# Test backend
curl http://localhost:8333/api/state

# Test TTS
curl -X POST http://localhost:8333/api/tts/synthesize \
  -H "Content-Type: application/json" \
  -d '{"text": "Testing voice"}'

# Test Ollama
curl http://localhost:11434/api/tags

# Test ComfyUI
curl http://localhost:8333/api/comfyui/status
```

## Debugging

### Backend Logs
The backend prints to stdout. Watch for:
- `[TTS]` - Voice synthesis status
- `[ComfyUI]` - Image generation status
- `[AutoTaunt]` - Auto-taunt system events
- `[WS-CHAT]` - Chat WebSocket messages
- WebSocket connection/disconnection

### Frontend Console
Check browser console for:
- WebSocket errors
- Fetch failures
- React component errors

### Common Issues

**"Connection refused"**
- Backend not running on 8333
- Ollama not running on 11434
- TTS container not running

**High VRAM usage**
- Check `ollama ps` for loaded models
- Use `ollama stop <model>` to unload
- Reduce `NUM_CTX` in chat.py

**No voice output**
- Start Kokoro: `docker start kokoro-tts`
- Or start Piper: `docker start piper`
- Falls back to pyttsx3 automatically

**Music player repeating first song**
- This was a React closure bug - event handlers captured stale state values
- Fixed by using refs (`currentTrackRef`, `shuffleRef`, `loopRef`) that stay in sync with state
- Pattern: Use `useRef` + `useEffect` to keep refs updated, then read refs in event handlers

### TTS Issues (IMPORTANT!)

Wyoming Piper (Docker TTS) can appear connected but fail to synthesize audio.

#### Quick Fix
```powershell
# 1. Restart container
docker restart piper
# or
docker restart kokoro-tts

# 2. Wait 5 seconds
Start-Sleep -Seconds 5

# 3. Restart backend or call reinitialize
curl -X POST http://localhost:8333/api/tts/reinitialize
```

#### Check TTS Status
```bash
curl http://localhost:8333/api/tts/status
```

### React Closure Gotcha

When adding event listeners in `useEffect`, the handler captures state values at creation time.

**Wrong:**
```javascript
useEffect(() => {
  audio.addEventListener('ended', () => {
    setTrack((current + 1) % total) // 'current' is stale!
  })
}, [])
```

**Correct:**
```javascript
const currentRef = useRef(current)
useEffect(() => { currentRef.current = current }, [current])

useEffect(() => {
  audio.addEventListener('ended', () => {
    setTrack((currentRef.current + 1) % total)
  })
}, [])
```

## Git Workflow

```bash
cd ARDN
git add -A
git commit -m "Description of changes"
git push
```

## Key Considerations

This is an escape room project for cybersecurity education:
- Keep VRAM usage low (students may have limited hardware)
- Pre-written scripts preferred over live AI (reliability)
- Fun > realism (it's a game!)
- Test audio/visual features before each session

---

*Document last updated: December 10, 2025*
