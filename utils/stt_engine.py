"""
Speech-to-Text Engine
Wrapper for Whisper model to transcribe audio.
"""

import whisper
import warnings
from typing import Optional, Union
import numpy as np
import ssl
import os

# Suppress warnings
warnings.filterwarnings("ignore")

# Fix SSL certificate verification issues for Python 3.14
# This allows Whisper to download models even with certificate issues
try:
    import certifi
    os.environ['SSL_CERT_FILE'] = certifi.where()
    os.environ['REQUESTS_CA_BUNDLE'] = certifi.where()
except ImportError:
    pass

# Create unverified context as fallback
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context


class STTEngine:
    """Speech-to-Text engine using OpenAI Whisper."""
    
    def __init__(self, model_size: str = "base", device: str = None):
        """
        Initialize STT engine with Whisper model.
        
        Args:
            model_size: Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
                       For A1 learners, 'base' or 'small' is recommended
            device: Device to run on ('cpu' or 'cuda'). Auto-detected if None
        """
        self.model_size = model_size
        self.device = device
        self.model = None
        
    def load_model(self):
        """Load the Whisper model. Call this before first use."""
        if self.model is None:
            print(f"Loading Whisper model '{self.model_size}'... This may take a moment.")
            self.model = whisper.load_model(self.model_size, device=self.device)
            print("Model loaded successfully!")
    
    def transcribe(
        self, 
        audio_path: str, 
        language: str = "nl",
        temperature: float = 0.0
    ) -> dict:
        """
        Transcribe audio file to text.
        
        Args:
            audio_path: Path to audio file
            language: Language code (default: 'nl' for Dutch)
            temperature: Sampling temperature (0 = more deterministic)
            
        Returns:
            Dictionary with 'text' and full Whisper result
        """
        if self.model is None:
            self.load_model()
        
        # Transcribe
        result = self.model.transcribe(
            audio_path,
            language=language,
            temperature=temperature,
            fp16=False  # Disable FP16 for CPU compatibility
        )
        
        return {
            'text': result['text'].strip(),
            'full_result': result
        }
    
    def transcribe_audio_data(
        self,
        audio_data: Union[np.ndarray, bytes],
        language: str = "nl"
    ) -> dict:
        """
        Transcribe audio from numpy array or bytes.
        
        Args:
            audio_data: Audio as numpy array or bytes
            language: Language code
            
        Returns:
            Dictionary with transcription result
        """
        if self.model is None:
            self.load_model()
        
        # If bytes, need to convert - for now, recommend using file path
        # This is a simplified version
        if isinstance(audio_data, bytes):
            raise NotImplementedError(
                "Direct bytes transcription not implemented. "
                "Please save to file and use transcribe() method."
            )
        
        result = self.model.transcribe(
            audio_data,
            language=language,
            fp16=False
        )
        
        return {
            'text': result['text'].strip(),
            'full_result': result
        }
    
    def get_model_info(self) -> dict:
        """
        Get information about the loaded model.
        
        Returns:
            Dictionary with model information
        """
        return {
            'model_size': self.model_size,
            'device': self.device,
            'loaded': self.model is not None
        }


# Lazy-loaded global instance
_global_stt_engine: Optional[STTEngine] = None


def get_stt_engine(model_size: str = "base") -> STTEngine:
    """
    Get or create a global STT engine instance (singleton pattern).
    
    Args:
        model_size: Whisper model size
        
    Returns:
        STTEngine instance
    """
    global _global_stt_engine
    
    if _global_stt_engine is None:
        _global_stt_engine = STTEngine(model_size=model_size)
    
    return _global_stt_engine


def transcribe_audio(audio_path: str, language: str = "nl", model_size: str = "base") -> str:
    """
    Quick helper function to transcribe audio.
    
    Args:
        audio_path: Path to audio file
        language: Language code
        model_size: Whisper model size
        
    Returns:
        Transcribed text
    """
    engine = get_stt_engine(model_size=model_size)
    result = engine.transcribe(audio_path, language=language)
    return result['text']
