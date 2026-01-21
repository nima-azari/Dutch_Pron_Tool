"""
Text-to-Speech Engine
Wrapper for gTTS to generate Dutch pronunciation audio.
"""

import io
from gtts import gTTS
import tempfile
import os
from typing import Union


class TTSEngine:
    """Text-to-Speech engine for Dutch pronunciation."""
    
    def __init__(self, language: str = 'nl', slow: bool = False):
        """
        Initialize TTS engine.
        
        Args:
            language: Language code (default: 'nl' for Dutch)
            slow: Whether to speak slowly (useful for beginners)
        """
        self.language = language
        self.slow = slow
    
    def generate_audio(self, text: str, slow: bool = None) -> bytes:
        """
        Generate audio from text and return as bytes.
        
        Args:
            text: The text to convert to speech
            slow: Override default slow setting
            
        Returns:
            Audio data as bytes
        """
        use_slow = slow if slow is not None else self.slow
        
        # Generate TTS
        tts = gTTS(text=text, lang=self.language, slow=use_slow)
        
        # Save to bytes buffer
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        
        return audio_buffer.read()
    
    def save_audio(self, text: str, filepath: str, slow: bool = None) -> str:
        """
        Generate audio and save to file.
        
        Args:
            text: The text to convert to speech
            filepath: Path where to save the audio file
            slow: Override default slow setting
            
        Returns:
            Path to the saved audio file
        """
        use_slow = slow if slow is not None else self.slow
        
        tts = gTTS(text=text, lang=self.language, slow=use_slow)
        tts.save(filepath)
        
        return filepath
    
    def generate_temp_audio(self, text: str, slow: bool = None) -> str:
        """
        Generate audio and save to a temporary file.
        
        Args:
            text: The text to convert to speech
            slow: Override default slow setting
            
        Returns:
            Path to the temporary audio file
        """
        use_slow = slow if slow is not None else self.slow
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        temp_path = temp_file.name
        temp_file.close()
        
        # Generate and save
        tts = gTTS(text=text, lang=self.language, slow=use_slow)
        tts.save(temp_path)
        
        return temp_path
    
    def set_speed(self, slow: bool):
        """
        Set default speaking speed.
        
        Args:
            slow: True for slow speech, False for normal
        """
        self.slow = slow
    
    def set_language(self, language: str):
        """
        Change the language.
        
        Args:
            language: Language code (e.g., 'nl', 'en', 'de')
        """
        self.language = language


def generate_pronunciation_audio(text: str, slow: bool = False, language: str = 'nl') -> bytes:
    """
    Quick helper function to generate Dutch pronunciation audio.
    
    Args:
        text: Text to pronounce
        slow: Whether to speak slowly
        language: Language code
        
    Returns:
        Audio bytes
    """
    engine = TTSEngine(language=language, slow=slow)
    return engine.generate_audio(text)
