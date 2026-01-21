"""
WhisperD-NL STT Engine
Wrapper for WhisperD-NL: Fine-tuned Whisper for Dutch Speech Recognition.
Model: pevers/whisperd-nl (based on openai/whisper-large-v3)
Fine-tuned on Corpus Gesproken Nederlands (CGN) for Dutch.
"""

import warnings
from typing import Optional
import os

# Suppress warnings
warnings.filterwarnings("ignore")

# Check if transformers is available
TRANSFORMERS_AVAILABLE = False

try:
    from transformers import AutoProcessor, AutoModelForSpeechSeq2Seq
    import torch
    import soundfile as sf
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    pass


def check_dependencies():
    """Check if required dependencies are installed."""
    if not TRANSFORMERS_AVAILABLE:
        return False, "transformers, torch, and soundfile are required but not installed."
    return True, "Dependencies available"


class NvidiaSTTEngine:
    """Speech-to-Text engine using WhisperD-NL fine-tuned for Dutch."""
    
    def __init__(self, model_name: str = "pevers/whisperd-nl"):
        """
        Initialize WhisperD-NL STT engine.
        
        Args:
            model_name: Model identifier (default: pevers/whisperd-nl)
        """
        self.model_name = model_name
        self.model = None
        self.processor = None
        
    def load_model(self):
        """Load the WhisperD-NL model. Call this before first use."""
        available, msg = check_dependencies()
        if not available:
            raise ImportError(
                f"{msg}\n\n"
                "To use WhisperD-NL, install:\n"
                "  pip install transformers torch soundfile\n"
            )
        
        if self.model is None:
            print(f"Loading WhisperD-NL model '{self.model_name}'...")
            print("This may take a moment (downloading fine-tuned Whisper model).")
            
            try:
                from transformers import AutoProcessor, AutoModelForSpeechSeq2Seq
                
                # Load processor and model
                self.processor = AutoProcessor.from_pretrained(self.model_name)
                self.model = AutoModelForSpeechSeq2Seq.from_pretrained(self.model_name)
                
                # Move to GPU if available
                if torch.cuda.is_available():
                    self.model = self.model.cuda()
                    print("✅ WhisperD-NL model loaded successfully (GPU)!")
                else:
                    print("✅ WhisperD-NL model loaded successfully (CPU)!")
                    
            except Exception as e:
                raise RuntimeError(
                    f"Failed to load WhisperD-NL model: {e}\n\n"
                    "Make sure you have:\n"
                    "1. Installed transformers, torch, and soundfile\n"
                    "2. Internet connection for downloading the model\n"
                    "3. Sufficient disk space (~3GB for whisper-large-v3 based model)"
                )
    
    def transcribe(
        self, 
        audio_path: str, 
        language: str = "nl"
    ) -> dict:
        """
        Transcribe audio file to text.
        
        Args:
            audio_path: Path to audio file
            language: Language code (default: 'nl' for Dutch)
            
        Returns:
            Dictionary with 'text' and full result
        """
        if self.model is None:
            self.load_model()
        
        try:
            import soundfile as sf
            
            # Load and preprocess audio
            audio, sr = sf.read(audio_path)
            inputs = self.processor(audio, sampling_rate=sr, return_tensors="pt")
            
            # Move inputs to GPU if model is on GPU
            if next(self.model.parameters()).is_cuda:
                inputs = {k: v.cuda() if isinstance(v, torch.Tensor) else v 
                         for k, v in inputs.items()}
            
            # Generate transcription
            with torch.no_grad():
                predicted_ids = self.model.generate(inputs.input_features)
            
            # Decode to text
            transcription = self.processor.batch_decode(predicted_ids, skip_special_tokens=True)[0]
            
            return {
                'text': transcription.strip(),
                'full_result': {'text': transcription.strip()}
            }
            
        except Exception as e:
            print(f"Transcription error: {e}")
            return {
                'text': '',
                'full_result': {'error': str(e)}
            }
    
    def get_model_info(self) -> dict:
        """
        Get information about the loaded model.
        
        Returns:
            Dictionary with model information
        """
        return {
            'model_name': self.model_name,
            'loaded': self.model is not None,
            'type': 'WhisperD-NL (Fine-tuned Whisper Large v3)',
            'language': 'Dutch (nl)',
            'base_model': 'openai/whisper-large-v3',
            'fine_tuned_on': 'Corpus Gesproken Nederlands (CGN)'
        }


# Lazy-loaded global instance
_global_nvidia_stt_engine: Optional[NvidiaSTTEngine] = None


def get_nvidia_stt_engine(model_name: str = "pevers/whisperd-nl") -> NvidiaSTTEngine:
    """
    Get or create a global WhisperD-NL STT engine instance (singleton pattern).
    
    Args:
        model_name: Model identifier (default: pevers/whisperd-nl)
        
    Returns:
        NvidiaSTTEngine instance
    """
    global _global_nvidia_stt_engine
    
    if _global_nvidia_stt_engine is None:
        _global_nvidia_stt_engine = NvidiaSTTEngine(model_name=model_name)
    
    return _global_nvidia_stt_engine


def transcribe_audio_nvidia(audio_path: str, language: str = "nl") -> str:
    """
    Quick helper function to transcribe audio using WhisperD-NL.
    
    Args:
        audio_path: Path to audio file
        language: Language code
        
    Returns:
        Transcribed text
    """
    engine = get_nvidia_stt_engine()
    result = engine.transcribe(audio_path, language=language)
    return result['text']


def is_nvidia_available() -> bool:
    """Check if WhisperD-NL dependencies are available."""
    return TRANSFORMERS_AVAILABLE
