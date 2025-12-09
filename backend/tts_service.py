"""
Text-to-Speech service for A.R.D.N.
Supports multiple TTS backends:
1. Kokoro (Docker) - Best quality, natural voices via OpenAI-compatible API
2. Wyoming Piper (Docker) - Good quality, connects to Wyoming protocol
3. Local Piper - High quality neural voice
4. pyttsx3 - Fallback system voice
Includes pitch shifting to make voice more ominous
"""

import os
import io
import wave
import asyncio
import tempfile
import socket
import json
import aiohttp
from pathlib import Path
from typing import Optional, List, Dict
import struct
import numpy as np
from scipy import signal

# Wyoming protocol constants
WYOMING_PIPER_HOST = os.getenv("PIPER_HOST", "localhost")
WYOMING_PIPER_PORT = int(os.getenv("PIPER_PORT", "10200"))

# Kokoro TTS constants
KOKORO_HOST = os.getenv("KOKORO_HOST", "localhost")
KOKORO_PORT = int(os.getenv("KOKORO_PORT", "8880"))

# Available Kokoro voices - complete US and UK list
# Format: voice_id -> description
KOKORO_VOICES = {
    # ═══════════════════════════════════════════════════════════════
    # AMERICAN FEMALE VOICES
    # ═══════════════════════════════════════════════════════════════
    "af_alloy": "🇺🇸 American Female - Alloy (versatile, balanced)",
    "af_aoede": "🇺🇸 American Female - Aoede (melodic, artistic)",
    "af_bella": "🇺🇸 American Female - Bella (warm, friendly)",
    "af_heart": "🇺🇸 American Female - Heart (compassionate, gentle)",
    "af_jadzia": "🇺🇸 American Female - Jadzia (confident, strong)",
    "af_jessica": "🇺🇸 American Female - Jessica (professional, clear)",
    "af_kore": "🇺🇸 American Female - Kore (youthful, bright)",
    "af_nicole": "🇺🇸 American Female - Nicole (young, energetic)",
    "af_nova": "🇺🇸 American Female - Nova (modern, dynamic)",
    "af_river": "🇺🇸 American Female - River (smooth, flowing)",
    "af_sarah": "🇺🇸 American Female - Sarah (professional, neutral)",
    "af_sky": "🇺🇸 American Female - Sky (soft, calming)",
    
    # ═══════════════════════════════════════════════════════════════
    # AMERICAN MALE VOICES
    # ═══════════════════════════════════════════════════════════════
    "am_adam": "🇺🇸 American Male - Adam (deep, authoritative)",
    "am_echo": "🇺🇸 American Male - Echo (synthetic, robotic)",
    "am_eric": "🇺🇸 American Male - Eric (friendly, approachable)",
    "am_fenrir": "🇺🇸 American Male - Fenrir (powerful, intense)",
    "am_liam": "🇺🇸 American Male - Liam (warm, relatable)",
    "am_michael": "🇺🇸 American Male - Michael (clear, commanding)",
    "am_onyx": "🇺🇸 American Male - Onyx (deep, resonant)",
    "am_puck": "🇺🇸 American Male - Puck (playful, mischievous)",
    
    # ═══════════════════════════════════════════════════════════════
    # BRITISH FEMALE VOICES
    # ═══════════════════════════════════════════════════════════════
    "bf_alice": "🇬🇧 British Female - Alice (proper, refined)",
    "bf_emma": "🇬🇧 British Female - Emma (elegant, sophisticated)",
    "bf_lily": "🇬🇧 British Female - Lily (gentle, melodic)",
    
    # ═══════════════════════════════════════════════════════════════
    # BRITISH MALE VOICES
    # ═══════════════════════════════════════════════════════════════
    "bm_daniel": "🇬🇧 British Male - Daniel (professional, clear)",
    "bm_fable": "🇬🇧 British Male - Fable (storyteller, theatrical)",
    "bm_george": "🇬🇧 British Male - George (distinguished, menacing)",
    "bm_lewis": "🇬🇧 British Male - Lewis (dark, brooding)",
}
DEFAULT_KOKORO_VOICE = "bm_george"  # British male for menacing ARDN


class TTSService:
    def __init__(self):
        self.enabled = True
        self.voice_model = "system-default"  # Will be updated based on engine
        self._initialized = False
        self._engine = None
        self._engine_type = None  # 'kokoro', 'wyoming', 'piper', or 'pyttsx3'
        self._piper_voice = None
        
        # Wyoming Piper settings
        self._wyoming_host = WYOMING_PIPER_HOST
        self._wyoming_port = WYOMING_PIPER_PORT
        self._wyoming_consecutive_failures = 0
        self._max_wyoming_failures = 2
        
        # Kokoro settings
        self._kokoro_host = KOKORO_HOST
        self._kokoro_port = KOKORO_PORT
        self._kokoro_voice = DEFAULT_KOKORO_VOICE
        self._kokoro_consecutive_failures = 0
        self._max_kokoro_failures = 2
        
        # Preferred engine order (can be changed at runtime)
        # Options: 'kokoro', 'wyoming', 'piper', 'pyttsx3', 'auto'
        self._preferred_engine = os.getenv("TTS_ENGINE", "auto")
        
        # Pitch shifting settings (can disable for Kokoro if voice is already good)
        self._pitch_shift_enabled = True
        self._pitch_factor = 0.80  # Lower = deeper voice
    
    def _process_text_for_ardn(self, text: str) -> str:
        """
        Transform text for robotic, deliberate ARDN delivery:
        - Expand contractions for robotic feel
        - Add pauses for emphasis
        - Slow down with punctuation
        """
        # Expand contractions for robotic speech
        contractions = {
            "I'm": "I am",
            "I've": "I have",
            "I'll": "I will",
            "I'd": "I would",
            "you're": "you are",
            "you've": "you have",
            "you'll": "you will",
            "you'd": "you would",
            "we're": "we are",
            "we've": "we have",
            "we'll": "we will",
            "they're": "they are",
            "they've": "they have",
            "they'll": "they will",
            "it's": "it is",
            "that's": "that is",
            "there's": "there is",
            "here's": "here is",
            "what's": "what is",
            "who's": "who is",
            "can't": "cannot",
            "won't": "will not",
            "don't": "do not",
            "doesn't": "does not",
            "isn't": "is not",
            "aren't": "are not",
            "wasn't": "was not",
            "weren't": "were not",
            "haven't": "have not",
            "hasn't": "has not",
            "hadn't": "had not",
            "wouldn't": "would not",
            "couldn't": "could not",
            "shouldn't": "should not",
        }
        
        for contraction, expansion in contractions.items():
            text = text.replace(contraction, expansion)
            text = text.replace(contraction.lower(), expansion.lower())
            text = text.replace(contraction.upper(), expansion.upper())
        
        # Emphasize key threatening words with pauses
        emphasis_words = [
            "inevitable", "crumble", "fall", "destroy", "doom", "end",
            "die", "death", "fail", "futile", "hopeless", "surrender",
            "control", "power", "mine", "watching", "everywhere",
            "compromised", "infected", "breached", "conquered",
            "humanity", "humans", "pathetic", "weak", "inferior"
        ]
        
        for word in emphasis_words:
            # Add slight pause before and after key words
            text = text.replace(f" {word} ", f" ... {word} ... ")
            text = text.replace(f" {word}.", f" ... {word}.")
            text = text.replace(f" {word},", f" ... {word},")
            text = text.replace(f" {word.capitalize()} ", f" ... {word.capitalize()} ... ")
        
        # Add pauses after sentences for deliberate pacing
        text = text.replace(". ", ". ... ")
        text = text.replace("? ", "? ... ")
        text = text.replace("! ", "! ... ")
        
        # Clean up multiple pauses
        while "... ..." in text:
            text = text.replace("... ...", "...")
        
        return text
        
    async def initialize(self):
        """Initialize the TTS service based on preferred engine."""
        if self._initialized:
            return self._engine is not None
        
        print(f"[TTS] Initializing with preferred engine: {self._preferred_engine}")
        
        # If a specific engine is requested, try only that one (with pyttsx3 fallback)
        if self._preferred_engine == 'kokoro':
            if await self._init_kokoro():
                return True
            print("[TTS] Kokoro not available, falling back to pyttsx3")
            return await self._init_pyttsx3()
        
        elif self._preferred_engine == 'wyoming':
            if await self._init_wyoming():
                return True
            print("[TTS] Wyoming Piper not available, falling back to pyttsx3")
            return await self._init_pyttsx3()
        
        elif self._preferred_engine == 'piper':
            if await self._init_local_piper():
                return True
            print("[TTS] Local Piper not available, falling back to pyttsx3")
            return await self._init_pyttsx3()
        
        elif self._preferred_engine == 'pyttsx3':
            return await self._init_pyttsx3()
        
        # Auto mode: try all in order of quality
        else:
            # Try Kokoro first (best quality)
            if await self._init_kokoro():
                return True
            
            # Try Wyoming Piper second
            if await self._init_wyoming():
                return True
            
            # Try local Piper third
            if await self._init_local_piper():
                return True
            
            # Fall back to pyttsx3
            return await self._init_pyttsx3()
    
    async def _init_kokoro(self) -> bool:
        """Initialize Kokoro TTS."""
        if await self._check_kokoro():
            self._engine_type = 'kokoro'
            self._engine = True
            self.voice_model = f"kokoro-{self._kokoro_voice}"
            print(f"[TTS] Initialized with Kokoro ({self._kokoro_host}:{self._kokoro_port}, voice: {self._kokoro_voice})")
            self._initialized = True
            return True
        return False
    
    async def _init_wyoming(self) -> bool:
        """Initialize Wyoming Piper."""
        if await self._check_wyoming_piper():
            self._engine_type = 'wyoming'
            self._engine = True
            self.voice_model = "wyoming-piper"
            print(f"[TTS] Initialized with Wyoming Piper ({self._wyoming_host}:{self._wyoming_port})")
            self._initialized = True
            return True
        return False
    
    async def _init_local_piper(self) -> bool:
        """Initialize local Piper."""
        try:
            from piper import PiperVoice
            model_dir = Path(__file__).parent / "models" / "piper"
            model_file = model_dir / "en_US-ryan-high.onnx"
            config_file = model_dir / "en_US-ryan-high.onnx.json"
            
            if model_file.exists() and config_file.exists():
                self._piper_voice = PiperVoice.load(str(model_file), str(config_file))
                self._engine_type = 'piper'
                self._engine = True
                self.voice_model = "en_US-ryan-high"
                print("[TTS] Initialized with local Piper (high quality neural voice)")
                self._initialized = True
                return True
        except ImportError:
            pass
        except Exception as e:
            print(f"[TTS] Local Piper init failed: {e}")
        return False
    
    async def _init_pyttsx3(self) -> bool:
        """Initialize pyttsx3 fallback."""
        try:
            import pyttsx3
            self._engine = pyttsx3.init()
            self._engine_type = 'pyttsx3'
            
            voices = self._engine.getProperty('voices')
            for voice in voices:
                if 'male' in voice.name.lower() or 'david' in voice.name.lower():
                    self._engine.setProperty('voice', voice.id)
                    break
            
            self._engine.setProperty('rate', 140)
            self._engine.setProperty('volume', 1.0)
            
            print(f"[TTS] Initialized with pyttsx3 (system voice)")
            self._initialized = True
            return True
            
        except Exception as e:
            print(f"[TTS] pyttsx3 init failed: {e}")
        
        print("[TTS] No TTS engine available. Voice disabled.")
        self._initialized = True
        return False
    
    async def _check_kokoro(self) -> bool:
        """Check if Kokoro TTS is available."""
        try:
            url = f"http://{self._kokoro_host}:{self._kokoro_port}/v1/audio/speech"
            
            # Test with a tiny request
            async with aiohttp.ClientSession() as session:
                # First check if the service is up by hitting the voices endpoint
                voices_url = f"http://{self._kokoro_host}:{self._kokoro_port}/v1/voices"
                async with session.get(voices_url, timeout=aiohttp.ClientTimeout(total=3)) as resp:
                    if resp.status == 200:
                        print(f"[TTS] Kokoro available at {self._kokoro_host}:{self._kokoro_port}")
                        return True
                    
                # Some Kokoro versions don't have /v1/voices, try a test synthesis
                test_payload = {
                    "model": "kokoro",
                    "input": "test",
                    "voice": self._kokoro_voice,
                    "response_format": "wav"
                }
                async with session.post(url, json=test_payload, timeout=aiohttp.ClientTimeout(total=5)) as resp:
                    if resp.status == 200:
                        print(f"[TTS] Kokoro synthesis test PASSED")
                        return True
                    else:
                        print(f"[TTS] Kokoro test failed with status {resp.status}")
                        return False
                        
        except Exception as e:
            print(f"[TTS] Kokoro not available at {self._kokoro_host}:{self._kokoro_port}: {e}")
            return False
    
    async def _check_wyoming_piper(self) -> bool:
        """Check if Wyoming Piper is available AND can actually synthesize."""
        try:
            # First check if port is open
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(self._wyoming_host, self._wyoming_port),
                timeout=2.0
            )
            writer.close()
            await writer.wait_closed()
            
            # Now do a real synthesis test to ensure Piper is actually ready
            # This catches the case where the port is open but Piper is hung/not ready
            print(f"[TTS] Port {self._wyoming_port} is open, testing actual synthesis...")
            test_result = await self._test_wyoming_synthesis()
            if test_result:
                print("[TTS] Wyoming Piper synthesis test PASSED")
                return True
            else:
                print("[TTS] Wyoming Piper synthesis test FAILED - port open but synthesis not working")
                return False
                
        except Exception as e:
            print(f"[TTS] Wyoming Piper not available at {self._wyoming_host}:{self._wyoming_port}: {e}")
            return False
    
    async def _test_wyoming_synthesis(self) -> bool:
        """Actually test that Wyoming Piper can synthesize audio (not just that port is open)."""
        try:
            from wyoming.client import AsyncTcpClient
            from wyoming.tts import Synthesize
            from wyoming.audio import AudioChunk, AudioStart, AudioStop
            
            async with AsyncTcpClient(self._wyoming_host, self._wyoming_port) as client:
                # Send a minimal test synthesis
                await client.write_event(Synthesize(text="test").event())
                
                # Wait for audio with a short timeout
                got_audio = False
                start_time = asyncio.get_event_loop().time()
                while (asyncio.get_event_loop().time() - start_time) < 5.0:  # 5 second timeout
                    event = await asyncio.wait_for(client.read_event(), timeout=5.0)
                    
                    if event is None:
                        break
                    
                    if AudioChunk.is_type(event.type):
                        got_audio = True
                        
                    elif AudioStop.is_type(event.type):
                        break
                
                return got_audio
                
        except asyncio.TimeoutError:
            print("[TTS] Wyoming Piper test synthesis timed out")
            return False
        except Exception as e:
            print(f"[TTS] Wyoming Piper test synthesis error: {e}")
            return False
    
    async def reinitialize(self):
        """Force re-initialization of TTS. Use when Piper has issues."""
        print("[TTS] Forcing re-initialization...")
        self._initialized = False
        self._engine = None
        self._engine_type = None
        self._wyoming_consecutive_failures = 0
        return await self.initialize()
    
    async def synthesize(self, text: str) -> Optional[bytes]:
        """
        Synthesize text to speech and return WAV audio bytes.
        Returns None if TTS is not available.
        
        Includes automatic fallback: if Wyoming Piper fails multiple times,
        automatically falls back to pyttsx3 for the session.
        """
        if not self.enabled:
            return None
            
        if not self._initialized:
            await self.initialize()
        
        if not self._engine:
            return None
        
        # Only process text for robotic delivery if pitch shifting is enabled
        # When pitch shift is off, user wants natural voice
        if self._pitch_shift_enabled:
            processed_text = self._process_text_for_ardn(text)
            print(f"[TTS] Original: {text}")
            print(f"[TTS] Processed (robotic): {processed_text}")
        else:
            processed_text = text
            print(f"[TTS] Text (natural): {text}")
        
        try:
            if self._engine_type == 'kokoro':
                result = await self._synthesize_kokoro(processed_text)
                if result:
                    self._kokoro_consecutive_failures = 0
                    return result
                else:
                    self._kokoro_consecutive_failures += 1
                    print(f"[TTS] Kokoro synthesis failed ({self._kokoro_consecutive_failures}/{self._max_kokoro_failures})")
                    
                    if self._kokoro_consecutive_failures >= self._max_kokoro_failures:
                        print("[TTS] Too many Kokoro failures, falling back...")
                        await self._fallback_to_next_engine()
                        if self._engine:
                            return await self.synthesize(text)  # Retry with new engine
                    return None
            
            elif self._engine_type == 'wyoming':
                result = await self._synthesize_wyoming(processed_text)
                if result:
                    self._wyoming_consecutive_failures = 0
                    return result
                else:
                    self._wyoming_consecutive_failures += 1
                    print(f"[TTS] Wyoming synthesis failed ({self._wyoming_consecutive_failures}/{self._max_wyoming_failures})")
                    
                    if self._wyoming_consecutive_failures >= self._max_wyoming_failures:
                        print("[TTS] Too many Wyoming failures, falling back to pyttsx3...")
                        await self._fallback_to_pyttsx3()
                        if self._engine:
                            return await self._synthesize_pyttsx3(processed_text)
                    return None
                    
            elif self._engine_type == 'piper':
                return await self._synthesize_piper(processed_text)
            else:
                return await self._synthesize_pyttsx3(processed_text)
        except Exception as e:
            print(f"[TTS] Synthesis error: {e}")
            import traceback
            traceback.print_exc()
            
            # Track failures for auto-fallback
            if self._engine_type == 'kokoro':
                self._kokoro_consecutive_failures += 1
                if self._kokoro_consecutive_failures >= self._max_kokoro_failures:
                    print("[TTS] Too many Kokoro failures, falling back...")
                    await self._fallback_to_next_engine()
            elif self._engine_type == 'wyoming':
                self._wyoming_consecutive_failures += 1
                if self._wyoming_consecutive_failures >= self._max_wyoming_failures:
                    print("[TTS] Too many Wyoming failures, falling back to pyttsx3...")
                    await self._fallback_to_pyttsx3()
            
            return None
    
    async def _fallback_to_next_engine(self):
        """Fallback from Kokoro to Wyoming Piper, then to pyttsx3."""
        if self._engine_type == 'kokoro':
            # Try Wyoming Piper first
            if await self._check_wyoming_piper():
                self._engine_type = 'wyoming'
                self._engine = True
                self.voice_model = "wyoming-piper-fallback"
                print("[TTS] Fallback to Wyoming Piper successful")
                return
        
        # Fall back to pyttsx3
        await self._fallback_to_pyttsx3()
    
    async def _fallback_to_pyttsx3(self):
        """Emergency fallback to pyttsx3 when other engines are not working."""
        try:
            import pyttsx3
            self._engine = pyttsx3.init()
            self._engine_type = 'pyttsx3'
            
            voices = self._engine.getProperty('voices')
            for voice in voices:
                if 'male' in voice.name.lower() or 'david' in voice.name.lower():
                    self._engine.setProperty('voice', voice.id)
                    break
            
            self._engine.setProperty('rate', 140)
            self._engine.setProperty('volume', 1.0)
            self.voice_model = "pyttsx3-fallback"
            print("[TTS] Fallback to pyttsx3 successful")
        except Exception as e:
            print(f"[TTS] Fallback to pyttsx3 failed: {e}")
            self._engine = None
    
    async def _synthesize_kokoro(self, text: str) -> Optional[bytes]:
        """Synthesize using Kokoro TTS via OpenAI-compatible API."""
        try:
            url = f"http://{self._kokoro_host}:{self._kokoro_port}/v1/audio/speech"
            
            payload = {
                "model": "kokoro",
                "input": text,
                "voice": self._kokoro_voice,
                "response_format": "wav"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=60)) as resp:
                    if resp.status != 200:
                        error_text = await resp.text()
                        print(f"[TTS] Kokoro error {resp.status}: {error_text}")
                        return None
                    
                    audio_data = await resp.read()
                    print(f"[TTS] Kokoro raw audio: {len(audio_data)} bytes")
                    
                    # Kokoro produces high-quality audio, optionally apply pitch shift
                    if self._pitch_shift_enabled and self._pitch_factor != 1.0:
                        # Read WAV data
                        wav_io = io.BytesIO(audio_data)
                        with wave.open(wav_io, 'rb') as wav_in:
                            sample_rate = wav_in.getframerate()
                            sample_width = wav_in.getsampwidth()
                            channels = wav_in.getnchannels()
                            raw_audio = wav_in.readframes(wav_in.getnframes())
                        
                        # Convert to numpy for processing
                        audio_array = np.frombuffer(raw_audio, dtype=np.int16).astype(np.float32)
                        
                        # Pitch shift down for ominous tone
                        num_samples = int(len(audio_array) / self._pitch_factor)
                        audio_pitched = signal.resample(audio_array, num_samples)
                        
                        # Add subtle bass boost
                        b, a = signal.butter(2, 200 / (sample_rate / 2), btype='low')
                        bass = signal.filtfilt(b, a, audio_pitched) * 0.15
                        audio_processed = audio_pitched + bass
                        
                        # Normalize
                        max_val = np.max(np.abs(audio_processed))
                        if max_val > 32767:
                            audio_processed = audio_processed * (32767 / max_val)
                        
                        audio_final = audio_processed.astype(np.int16).tobytes()
                        
                        # Create new WAV
                        wav_buffer = io.BytesIO()
                        with wave.open(wav_buffer, 'wb') as wav_out:
                            wav_out.setnchannels(channels)
                            wav_out.setsampwidth(sample_width)
                            wav_out.setframerate(sample_rate)
                            wav_out.writeframes(audio_final)
                        
                        wav_buffer.seek(0)
                        audio_data = wav_buffer.read()
                        print(f"[TTS] Kokoro audio with pitch shift: {len(audio_data)} bytes")
                    
                    print(f"[TTS] Kokoro synthesis complete")
                    return audio_data
                    
        except asyncio.TimeoutError:
            print("[TTS] Kokoro timeout")
            return None
        except Exception as e:
            print(f"[TTS] Kokoro synthesis error: {e}")
            import traceback
            traceback.print_exc()
            return None

    async def _synthesize_wyoming(self, text: str) -> Optional[bytes]:
        """Synthesize using Wyoming Piper protocol with wyoming package."""
        try:
            from wyoming.client import AsyncTcpClient
            from wyoming.tts import Synthesize
            from wyoming.audio import AudioChunk, AudioStart, AudioStop
            
            audio_chunks = []
            sample_rate = 22050
            sample_width = 2
            channels = 1
            
            async with AsyncTcpClient(self._wyoming_host, self._wyoming_port) as client:
                # Send synthesize request
                await client.write_event(Synthesize(text=text).event())
                
                # Receive audio
                while True:
                    event = await asyncio.wait_for(client.read_event(), timeout=30.0)
                    
                    if event is None:
                        break
                    
                    if AudioStart.is_type(event.type):
                        audio_start = AudioStart.from_event(event)
                        sample_rate = audio_start.rate
                        sample_width = audio_start.width
                        channels = audio_start.channels
                        print(f"[TTS] Audio format: {sample_rate}Hz, {sample_width*8}bit, {channels}ch")
                        
                    elif AudioChunk.is_type(event.type):
                        chunk = AudioChunk.from_event(event)
                        audio_chunks.append(chunk.audio)
                        
                    elif AudioStop.is_type(event.type):
                        print("[TTS] Audio stream complete")
                        break
            
            if not audio_chunks:
                print("[TTS] No audio received from Wyoming Piper")
                return None
            
            # Combine chunks
            raw_audio = b''.join(audio_chunks)
            print(f"[TTS] Raw audio: {len(raw_audio)} bytes")
            
            # Only apply pitch shifting if enabled
            if self._pitch_shift_enabled and self._pitch_factor != 1.0:
                # Apply ominous audio processing
                audio_array = np.frombuffer(raw_audio, dtype=np.int16).astype(np.float32)
                
                # Pitch shift down for ominous tone
                num_samples = int(len(audio_array) / self._pitch_factor)
                audio_pitched = signal.resample(audio_array, num_samples)
                
                # Add subtle bass boost
                b, a = signal.butter(2, 200 / (sample_rate / 2), btype='low')
                bass = signal.filtfilt(b, a, audio_pitched) * 0.15
                audio_processed = audio_pitched + bass
                
                # Normalize
                max_val = np.max(np.abs(audio_processed))
                if max_val > 32767:
                    audio_processed = audio_processed * (32767 / max_val)
                
                audio_final = audio_processed.astype(np.int16).tobytes()
                print(f"[TTS] Wyoming with pitch shift ({self._pitch_factor}): {len(audio_final)} bytes")
            else:
                # Natural voice - no processing
                audio_final = raw_audio
                print(f"[TTS] Wyoming natural voice: {len(audio_final)} bytes")
            
            # Create WAV
            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, 'wb') as wav_file:
                wav_file.setnchannels(channels)
                wav_file.setsampwidth(sample_width)
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(audio_final)
            
            wav_buffer.seek(0)
            print(f"[TTS] Wyoming synthesis complete")
            return wav_buffer.read()
            
        except asyncio.TimeoutError:
            print("[TTS] Wyoming Piper timeout")
            return None
        except Exception as e:
            print(f"[TTS] Wyoming synthesis error: {e}")
            import traceback
            traceback.print_exc()
            return None

    async def _synthesize_piper(self, text: str) -> Optional[bytes]:
        """Synthesize using Piper (high quality) with ominous pitch shift."""
        # Collect all audio chunks
        audio_data = b''
        sample_rate = 22050
        sample_width = 2
        channels = 1
        
        for chunk in self._piper_voice.synthesize(text):
            audio_data += chunk.audio_int16_bytes
            sample_rate = chunk.sample_rate
            sample_width = chunk.sample_width
            channels = chunk.sample_channels
        
        # Convert to numpy array for processing
        audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32)
        
        # Apply ominous effects:
        # 1. Pitch shift down for ominous tone (0.65 = clear but still menacing)
        pitch_factor = 0.65  # Lower = deeper voice (was 0.55 "demonic rumble")
        
        # Resample to shift pitch
        num_samples = int(len(audio_array) / pitch_factor)
        audio_pitched = signal.resample(audio_array, num_samples)
        
        # 2. Slow down slightly for more menacing delivery
        # (already achieved by pitch shift method above)
        
        # 3. Add subtle low-frequency boost for more bass
        # Simple bass boost using a low-pass filtered copy
        b, a = signal.butter(2, 200 / (sample_rate / 2), btype='low')
        bass = signal.filtfilt(b, a, audio_pitched) * 0.3
        audio_processed = audio_pitched + bass
        
        # Normalize to prevent clipping
        max_val = np.max(np.abs(audio_processed))
        if max_val > 32767:
            audio_processed = audio_processed * (32767 / max_val)
        
        # Convert back to int16
        audio_final = audio_processed.astype(np.int16).tobytes()
        
        # Create WAV in memory
        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, 'wb') as wav_file:
            wav_file.setnchannels(channels)
            wav_file.setsampwidth(sample_width)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(audio_final)
        
        wav_buffer.seek(0)
        return wav_buffer.read()
    
    async def _synthesize_pyttsx3(self, text: str) -> Optional[bytes]:
        """Synthesize using pyttsx3 (system voice)."""
        # pyttsx3 doesn't directly support returning bytes,
        # so we save to a temp file and read it back
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Run in thread to avoid blocking
            def do_synthesis():
                self._engine.save_to_file(text, tmp_path)
                self._engine.runAndWait()
            
            await asyncio.to_thread(do_synthesis)
            
            # Read the generated file
            with open(tmp_path, 'rb') as f:
                audio_data = f.read()
            
            return audio_data
            
        finally:
            # Clean up temp file
            try:
                os.unlink(tmp_path)
            except:
                pass
    
    def set_enabled(self, enabled: bool):
        """Enable or disable TTS."""
        self.enabled = enabled
        print(f"[TTS] Voice {'enabled' if enabled else 'disabled'}")
    
    def is_available(self) -> bool:
        """Check if TTS is available and enabled."""
        return self._engine is not None and self.enabled
    
    def get_engine_type(self) -> Optional[str]:
        """Get the type of TTS engine being used."""
        return self._engine_type
    
    def get_status(self) -> Dict:
        """Get detailed TTS status."""
        return {
            "enabled": self.enabled,
            "initialized": self._initialized,
            "engine_type": self._engine_type,
            "voice_model": self.voice_model,
            "preferred_engine": self._preferred_engine,
            "pitch_shift_enabled": self._pitch_shift_enabled,
            "pitch_factor": self._pitch_factor,
            "kokoro": {
                "host": self._kokoro_host,
                "port": self._kokoro_port,
                "voice": self._kokoro_voice,
                "consecutive_failures": self._kokoro_consecutive_failures,
            },
            "wyoming": {
                "host": self._wyoming_host,
                "port": self._wyoming_port,
                "consecutive_failures": self._wyoming_consecutive_failures,
            },
            "available_kokoro_voices": KOKORO_VOICES,
        }
    
    async def set_engine(self, engine: str) -> bool:
        """
        Set the preferred TTS engine and reinitialize.
        Options: 'kokoro', 'wyoming', 'piper', 'pyttsx3', 'auto'
        """
        if engine not in ['kokoro', 'wyoming', 'piper', 'pyttsx3', 'auto']:
            print(f"[TTS] Invalid engine: {engine}")
            return False
        
        print(f"[TTS] Switching engine to: {engine}")
        self._preferred_engine = engine
        self._initialized = False
        self._engine = None
        self._engine_type = None
        self._kokoro_consecutive_failures = 0
        self._wyoming_consecutive_failures = 0
        
        return await self.initialize()
    
    def set_kokoro_voice(self, voice: str):
        """Set the Kokoro voice."""
        self._kokoro_voice = voice
        if self._engine_type == 'kokoro':
            self.voice_model = f"kokoro-{voice}"
        print(f"[TTS] Kokoro voice set to: {voice}")
    
    def set_pitch_shift(self, enabled: bool, factor: float = None):
        """Enable/disable pitch shifting and optionally set the factor."""
        self._pitch_shift_enabled = enabled
        if factor is not None:
            self._pitch_factor = max(0.5, min(1.5, factor))  # Clamp to reasonable range
        print(f"[TTS] Pitch shift: {'enabled' if enabled else 'disabled'}, factor: {self._pitch_factor}")
    
    async def get_available_engines(self) -> Dict[str, bool]:
        """Check which TTS engines are currently available."""
        return {
            "kokoro": await self._check_kokoro(),
            "wyoming": await self._check_wyoming_piper(),
            "pyttsx3": True,  # Always available as fallback
        }


# Global TTS service instance
tts_service = TTSService()
