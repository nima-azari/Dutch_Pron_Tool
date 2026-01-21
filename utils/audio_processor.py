"""
Audio Processor
Handle audio format conversion and preprocessing for Whisper.
"""

import io
import tempfile
import os
from pydub import AudioSegment
import numpy as np
import soundfile as sf
from typing import Union, Tuple


class AudioProcessor:
    """Process and convert audio files for speech recognition."""
    
    @staticmethod
    def convert_to_wav(audio_data: bytes, input_format: str = None) -> bytes:
        """
        Convert audio bytes to WAV format.
        
        Args:
            audio_data: Audio data as bytes
            input_format: Input format (e.g., 'webm', 'mp3', 'ogg')
                         If None, will try to auto-detect
            
        Returns:
            WAV audio data as bytes
        """
        # Load audio from bytes
        audio = AudioSegment.from_file(
            io.BytesIO(audio_data),
            format=input_format
        )
        
        # Convert to WAV
        wav_buffer = io.BytesIO()
        audio.export(wav_buffer, format="wav")
        wav_buffer.seek(0)
        
        return wav_buffer.read()
    
    @staticmethod
    def normalize_for_whisper(audio_data: bytes, input_format: str = None) -> str:
        """
        Normalize audio for Whisper (16kHz, mono, WAV).
        
        Args:
            audio_data: Audio data as bytes
            input_format: Input audio format
            
        Returns:
            Path to temporary normalized WAV file
        """
        # Load audio
        audio = AudioSegment.from_file(
            io.BytesIO(audio_data),
            format=input_format
        )
        
        # Convert to mono
        if audio.channels > 1:
            audio = audio.set_channels(1)
        
        # Set sample rate to 16kHz (Whisper's native rate)
        audio = audio.set_frame_rate(16000)
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
        temp_path = temp_file.name
        temp_file.close()
        
        # Export
        audio.export(temp_path, format="wav")
        
        return temp_path
    
    @staticmethod
    def save_uploaded_audio(audio_bytes: bytes, output_path: str, input_format: str = None):
        """
        Save uploaded audio to a file.
        
        Args:
            audio_bytes: Audio data
            output_path: Where to save the file
            input_format: Input format hint
        """
        with open(output_path, 'wb') as f:
            f.write(audio_bytes)
    
    @staticmethod
    def get_audio_duration(audio_data: bytes, input_format: str = None) -> float:
        """
        Get duration of audio in seconds.
        
        Args:
            audio_data: Audio data as bytes
            input_format: Input format
            
        Returns:
            Duration in seconds
        """
        audio = AudioSegment.from_file(
            io.BytesIO(audio_data),
            format=input_format
        )
        
        return len(audio) / 1000.0  # Convert ms to seconds
    
    @staticmethod
    def validate_audio(audio_data: bytes, max_duration: float = 30.0) -> Tuple[bool, str]:
        """
        Validate audio file.
        
        Args:
            audio_data: Audio data to validate
            max_duration: Maximum allowed duration in seconds
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not audio_data or len(audio_data) == 0:
            return False, "No audio data provided"
        
        try:
            duration = AudioProcessor.get_audio_duration(audio_data)
            
            if duration > max_duration:
                return False, f"Audio too long ({duration:.1f}s). Maximum is {max_duration}s"
            
            if duration < 0.5:
                return False, "Audio too short. Please speak for at least 0.5 seconds"
            
            return True, "Valid"
            
        except Exception as e:
            return False, f"Invalid audio format: {str(e)}"
    
    @staticmethod
    def cleanup_temp_file(filepath: str):
        """
        Delete a temporary file.
        
        Args:
            filepath: Path to file to delete
        """
        try:
            if os.path.exists(filepath):
                os.unlink(filepath)
        except Exception as e:
            print(f"Warning: Could not delete temp file {filepath}: {e}")


def process_audio_for_transcription(
    audio_data: bytes, 
    input_format: str = None
) -> str:
    """
    Quick helper to prepare audio for Whisper transcription.
    
    Args:
        audio_data: Raw audio bytes
        input_format: Format hint
        
    Returns:
        Path to processed WAV file (remember to clean up!)
    """
    processor = AudioProcessor()
    return processor.normalize_for_whisper(audio_data, input_format)
