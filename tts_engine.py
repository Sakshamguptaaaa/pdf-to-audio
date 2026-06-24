"""
tts_engine.py
Module for handling text-to-speech conversion and playback using edge-tts.
"""
import edge_tts
import asyncio
import pygame
import threading
import tempfile
import os
import logging

class TTSEngine:
    def __init__(self):
        self.is_paused = False
        self.is_stopped = False
        self.speaker_thread = None
        self.on_complete_callback = None
        self.temp_file = None
        
        # Initialize pygame mixer for audio playback
        try:
            pygame.mixer.init()
        except Exception as e:
            logging.error(f"Failed to init pygame mixer: {e}")
        
        # Curated list of high-quality English Neural voices from Microsoft
        self.voices = {
            "Aria (Female US)": "en-US-AriaNeural",
            "Guy (Male US)": "en-US-GuyNeural",
            "Sonia (Female UK)": "en-GB-SoniaNeural",
            "Ryan (Male UK)": "en-GB-RyanNeural",
            "Natasha (Female AU)": "en-AU-NatashaNeural",
            "William (Male AU)": "en-AU-WilliamNeural"
        }

    def get_voices(self) -> list:
        """Returns a list of available voice names."""
        return list(self.voices.keys())
        
    def get_voice_id(self, name: str) -> str:
        return self.voices.get(name, "en-US-AriaNeural")

    def play(self, text: str, voice_name: str = None, rate: int = 0, on_complete=None):
        """Starts generating and reading the text in a background thread."""
        self.stop() # Ensure previous reading is stopped
        
        self.is_paused = False
        self.is_stopped = False
        self.on_complete_callback = on_complete

        self.speaker_thread = threading.Thread(
            target=self._generate_and_play, 
            args=(text, voice_name, rate), 
            daemon=True
        )
        self.speaker_thread.start()

    def _generate_and_play(self, text: str, voice_name: str, rate: int):
        try:
            # 1. Generate audio to a temporary file
            voice_id = self.get_voice_id(voice_name)
            
            # format rate as string (e.g. "+10%", "-20%")
            rate_str = f"+{rate}%" if rate >= 0 else f"{rate}%"
            
            # Create a temporary file
            fd, self.temp_file = tempfile.mkstemp(suffix=".mp3")
            os.close(fd)
            
            communicate = edge_tts.Communicate(text, voice_id, rate=rate_str)
            asyncio.run(communicate.save(self.temp_file))
            
            if self.is_stopped:
                self._cleanup_temp_file()
                return

            # 2. Play the audio using pygame
            pygame.mixer.music.load(self.temp_file)
            pygame.mixer.music.play()
            
            # Wait for playback to finish naturally or handle pause/stop
            while pygame.mixer.music.get_busy() or self.is_paused:
                if self.is_stopped:
                    pygame.mixer.music.stop()
                    break
                pygame.time.Clock().tick(10)
                
            pygame.mixer.music.unload()
            self._cleanup_temp_file()
            
            if not self.is_stopped and self.on_complete_callback:
                self.on_complete_callback()
                
        except Exception as e:
            logging.error(f"TTS Engine Error: {e}")
            self._cleanup_temp_file()

    def pause_resume(self) -> bool:
        """Toggles pause state. Returns True if paused, False if resumed."""
        if self.speaker_thread and self.speaker_thread.is_alive():
            self.is_paused = not self.is_paused
            if self.is_paused:
                pygame.mixer.music.pause()
            else:
                pygame.mixer.music.unpause()
            return self.is_paused
        return False

    def stop(self):
        """Stops reading."""
        self.is_stopped = True
        self.is_paused = False
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
            try:
                pygame.mixer.music.unload()
            except AttributeError:
                pass # Unload is newer pygame version only
            
        if self.speaker_thread and self.speaker_thread.is_alive():
            self.speaker_thread.join(timeout=2.0)
            
        self._cleanup_temp_file()

    def _cleanup_temp_file(self):
        if self.temp_file and os.path.exists(self.temp_file):
            try:
                os.remove(self.temp_file)
            except Exception:
                # On Windows, Pygame sometimes holds the file lock
                pass
            self.temp_file = None
            
    def export_to_audio(self, text: str, output_path: str, voice_name: str = None, rate: int = 0):
        """Exports text to an audio file synchronously."""
        try:
            voice_id = self.get_voice_id(voice_name)
            rate_str = f"+{rate}%" if rate >= 0 else f"{rate}%"
            
            communicate = edge_tts.Communicate(text, voice_id, rate=rate_str)
            asyncio.run(communicate.save(output_path))
            return True
        except Exception as e:
            logging.error(f"Failed to export audio: {e}")
            return False
