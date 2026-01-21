"""
Wav2Vec2 STT Engine
Wrapper for Wav2Vec2 XLS-R: Literal acoustic model for Dutch.
Model: facebook/wav2vec2-large-xlsr-53-dutch
Uses CTC (Connectionist Temporal Classification) for strict, literal transcription.
"""

import warnings
from typing import Optional
import os

# Suppress warnings
warnings.filterwarnings("ignore")

# Check if transformers is available
TRANSFORMERS_AVAILABLE = False

try:
    from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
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


class Wav2Vec2Engine:
    """Speech-to-Text engine using Wav2Vec2 XLS-R for strict Dutch pronunciation."""
    
    def __init__(self, model_name: str = "facebook/wav2vec2-large-xlsr-53-dutch"):
        """
        Initialize Wav2Vec2 STT engine.
        
        Args:
            model_name: Model identifier (default: facebook/wav2vec2-large-xlsr-53-dutch)
        """
        self.model_name = model_name
        self.model = None
        self.processor = None
        
    def load_model(self):
        """Load the Wav2Vec2 model. Call this before first use."""
        available, msg = check_dependencies()
        if not available:
            raise ImportError(
                f"{msg}\n\n"
                "To use Wav2Vec2, install:\n"
                "  pip install transformers torch soundfile\n"
            )
        
        if self.model is None:
            print(f"Loading Wav2Vec2 model '{self.model_name}'...")
            print("This is a literal acoustic model - it will be strict about pronunciation!")
            
            try:
                from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
                
                # Load processor and model
                self.processor = Wav2Vec2Processor.from_pretrained(self.model_name)
                self.model = Wav2Vec2ForCTC.from_pretrained(self.model_name)
                
                # Move to GPU if available
                if torch.cuda.is_available():
                    self.model = self.model.cuda()
                    print("✅ Wav2Vec2 model loaded successfully (GPU)!")
                else:
                    print("✅ Wav2Vec2 model loaded successfully (CPU)!")
                    
            except Exception as e:
                raise RuntimeError(
                    f"Failed to load Wav2Vec2 model: {e}\n\n"
                    "Make sure you have:\n"
                    "1. Installed transformers, torch, and soundfile\n"
                    "2. Internet connection for downloading the model\n"
                    "3. Sufficient disk space (~1GB for the model)"
                )
    
    def transcribe(
        self, 
        audio_path: str, 
        language: str = "nl"
    ) -> dict:
        """
        Transcribe audio file to text using literal CTC decoding.
        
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
            
            # Load audio
            audio_input, sample_rate = sf.read(audio_path)
            
            # Process audio to inputs (Wav2Vec2 expects 16kHz)
            inputs = self.processor(
                audio_input, 
                sampling_rate=sample_rate, 
                return_tensors="pt", 
                padding=True
            )
            
            # Move inputs to GPU if model is on GPU
            if next(self.model.parameters()).is_cuda:
                inputs = {k: v.cuda() if isinstance(v, torch.Tensor) else v 
                         for k, v in inputs.items()}
            
            # Get logits (raw predictions) - The "Literal" path
            with torch.no_grad():
                logits = self.model(inputs.input_values).logits
            
            # Decode using Greedy Search (most literal, least forgiving)
            predicted_ids = torch.argmax(logits, dim=-1)
            transcription = self.processor.batch_decode(predicted_ids)[0]
            
            return {
                'text': transcription.strip(),
                'full_result': {'text': transcription.strip(), 'method': 'CTC-greedy'}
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
            'type': 'Wav2Vec2 XLS-R (CTC - Strict/Literal)',
            'language': 'Dutch (nl)',
            'decoding': 'Greedy CTC (No language model)',
            'strictness': 'High - Maps audio directly to letters'
        }


# Lazy-loaded global instance
_global_wav2vec2_engine: Optional[Wav2Vec2Engine] = None


def get_wav2vec2_engine(model_name: str = "facebook/wav2vec2-large-xlsr-53-dutch") -> Wav2Vec2Engine:
    """
    Get or create a global Wav2Vec2 engine instance (singleton pattern).
    
    Args:
        model_name: Model identifier (default: facebook/wav2vec2-large-xlsr-53-dutch)
        
    Returns:
        Wav2Vec2Engine instance
    """
    global _global_wav2vec2_engine
    
    if _global_wav2vec2_engine is None:
        _global_wav2vec2_engine = Wav2Vec2Engine(model_name=model_name)
    
    return _global_wav2vec2_engine


def transcribe_audio_wav2vec2(audio_path: str, language: str = "nl") -> str:
    """
    Quick helper function to transcribe audio using Wav2Vec2.
    
    Args:
        audio_path: Path to audio file
        language: Language code
        
    Returns:
        Transcribed text
    """
    engine = get_wav2vec2_engine()
    result = engine.transcribe(audio_path, language=language)
    return result['text']


def is_wav2vec2_available() -> bool:
    """Check if Wav2Vec2 dependencies are available."""
    return TRANSFORMERS_AVAILABLE
