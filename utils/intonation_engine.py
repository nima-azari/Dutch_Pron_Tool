"""
Intonation Analysis Engine
Analyzes pitch contours (melody/intonation) using Praat and Dynamic Time Warping.
This helps detect flat/monotone speech vs proper Dutch intonation.
"""

import warnings
import numpy as np
import matplotlib.pyplot as plt
from typing import Tuple, Optional
import io

# Suppress warnings
warnings.filterwarnings("ignore")

# Check if dependencies are available
PARSELMOUTH_AVAILABLE = False
DTW_AVAILABLE = False

try:
    import parselmouth
    from parselmouth.praat import call
    PARSELMOUTH_AVAILABLE = True
except ImportError:
    pass

try:
    from fastdtw import fastdtw
    from scipy.spatial.distance import euclidean
    DTW_AVAILABLE = True
except ImportError:
    pass


def check_dependencies() -> Tuple[bool, str]:
    """Check if required dependencies are installed."""
    if not PARSELMOUTH_AVAILABLE:
        return False, "praat-parselmouth is required but not installed."
    if not DTW_AVAILABLE:
        return False, "fastdtw and scipy are required but not installed."
    return True, "All dependencies available"


class IntonationEngine:
    """Analyzes pitch contours and compares intonation patterns."""
    
    def __init__(self, pitch_floor: float = 75.0, pitch_ceiling: float = 500.0):
        """
        Initialize the intonation engine.
        
        Args:
            pitch_floor: Minimum pitch to extract (Hz) - default 75Hz for male voices
            pitch_ceiling: Maximum pitch to extract (Hz) - default 500Hz for female voices
        """
        self.pitch_floor = pitch_floor
        self.pitch_ceiling = pitch_ceiling
    
    def extract_pitch(self, audio_path: str) -> np.ndarray:
        """
        Extract pitch contour (F0) from audio file using Praat.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Numpy array of pitch values (Hz), with 0 for unvoiced segments
        """
        available, msg = check_dependencies()
        if not available:
            raise ImportError(f"{msg}\nInstall with: pip install praat-parselmouth fastdtw scipy")
        
        try:
            # Load audio using Parselmouth (Praat wrapper)
            sound = parselmouth.Sound(audio_path)
            
            # Extract pitch using Praat's autocorrelation method
            pitch = call(sound, "To Pitch", 0.0, self.pitch_floor, self.pitch_ceiling)
            
            # Get pitch values at regular time intervals
            pitch_values = pitch.selected_array['frequency']
            
            # Ensure 1-D array (flatten if needed)
            if pitch_values.ndim > 1:
                pitch_values = pitch_values.flatten()
            
            # Replace undefined (unvoiced) regions with 0
            pitch_values = np.nan_to_num(pitch_values, nan=0.0)
            
            # Ensure it's a 1-D numpy array
            pitch_values = np.asarray(pitch_values).ravel()
            
            return pitch_values
            
        except Exception as e:
            print(f"Pitch extraction error: {e}")
            import traceback
            traceback.print_exc()
            return np.array([])
    
    def normalize_pitch(self, pitch_values: np.ndarray) -> np.ndarray:
        """
        Normalize pitch contour (z-score normalization).
        This removes absolute pitch differences (male vs female voice)
        and focuses on the SHAPE of the intonation curve.
        
        Args:
            pitch_values: Raw pitch values
            
        Returns:
            Normalized pitch values (mean=0, std=1) as 1-D array
        """
        # Ensure input is 1-D
        pitch_values = np.asarray(pitch_values).ravel()
        
        # Filter out zeros (unvoiced segments) for statistics
        voiced = pitch_values[pitch_values > 0]
        
        if len(voiced) == 0:
            return pitch_values
        
        mean_pitch = np.mean(voiced)
        std_pitch = np.std(voiced)
        
        if std_pitch < 1e-6:  # Avoid division by zero
            return pitch_values
        
        # Normalize: (x - mean) / std
        # Use array operations to ensure 1-D output
        normalized = np.zeros_like(pitch_values, dtype=np.float64)
        mask = pitch_values > 0
        normalized[mask] = (pitch_values[mask] - mean_pitch) / std_pitch
        
        # Ensure output is 1-D
        return normalized.ravel()
    
    def find_speech_boundaries(self, pitch_values: np.ndarray, min_voiced_frames: int = 3) -> Tuple[int, int]:
        """
        Find the start and end indices of actual speech (non-silence).
        
        Args:
            pitch_values: Pitch contour array
            min_voiced_frames: Minimum consecutive voiced frames to consider as speech
            
        Returns:
            Tuple of (start_index, end_index) for speech region
        """
        # Find voiced regions (non-zero pitch)
        is_voiced = pitch_values > 0
        
        if not np.any(is_voiced):
            return 0, len(pitch_values)
        
        # Find first voiced frame
        voiced_indices = np.where(is_voiced)[0]
        
        if len(voiced_indices) == 0:
            return 0, len(pitch_values)
        
        # Find continuous voiced regions
        # Look for first substantial voiced segment
        start_idx = voiced_indices[0]
        
        # Look for last substantial voiced segment
        end_idx = voiced_indices[-1] + 1  # +1 to include the last frame
        
        # Add small padding to avoid cutting off too much
        padding = 2
        start_idx = max(0, start_idx - padding)
        end_idx = min(len(pitch_values), end_idx + padding)
        
        return start_idx, end_idx
    
    def trim_silence(self, pitch_values: np.ndarray) -> np.ndarray:
        """
        Trim silence from beginning and end of pitch contour.
        
        Args:
            pitch_values: Raw pitch values
            
        Returns:
            Trimmed pitch values containing only speech portion
        """
        start_idx, end_idx = self.find_speech_boundaries(pitch_values)
        return pitch_values[start_idx:end_idx]
    
    def compare_intonation(
        self, 
        teacher_audio_path: str, 
        student_audio_path: str,
        plot: bool = True
    ) -> Tuple[Optional[plt.Figure], float, dict]:
        """
        Compare intonation patterns between teacher and student using DTW.
        
        Args:
            teacher_audio_path: Path to reference (correct) audio
            student_audio_path: Path to user's recorded audio
            plot: Whether to generate matplotlib figure
            
        Returns:
            Tuple of (matplotlib figure or None, DTW distance, analysis dict)
        """
        available, msg = check_dependencies()
        if not available:
            raise ImportError(f"{msg}\nInstall with: pip install praat-parselmouth fastdtw scipy")
        
        try:
            # Extract pitch from both audio files
            teacher_pitch = self.extract_pitch(teacher_audio_path)
            student_pitch = self.extract_pitch(student_audio_path)
            
            # Ensure 1-D arrays
            teacher_pitch = np.asarray(teacher_pitch).ravel()
            student_pitch = np.asarray(student_pitch).ravel()
            
            if len(teacher_pitch) == 0 or len(student_pitch) == 0:
                return None, 100.0, {
                    'error': 'Failed to extract pitch from one or both audio files',
                    'teacher_length': len(teacher_pitch),
                    'student_length': len(student_pitch)
                }
            
            # CRITICAL: Trim silence from start and end before comparison
            # This prevents DTW from trying to align silence periods
            teacher_pitch_trimmed = self.trim_silence(teacher_pitch)
            student_pitch_trimmed = self.trim_silence(student_pitch)
            
            # Filter out zeros for better analysis
            teacher_voiced = teacher_pitch_trimmed[teacher_pitch_trimmed > 0]
            student_voiced = student_pitch_trimmed[student_pitch_trimmed > 0]
            
            if len(teacher_voiced) < 5 or len(student_voiced) < 5:
                return None, 100.0, {
                    'error': 'Insufficient voiced segments for analysis',
                    'teacher_voiced': len(teacher_voiced),
                    'student_voiced': len(student_voiced)
                }
            
            # Normalize trimmed pitch contours (without leading/trailing silence)
            teacher_norm = self.normalize_pitch(teacher_pitch_trimmed)
            student_norm = self.normalize_pitch(student_pitch_trimmed)
            
            # Ensure normalized arrays are also 1-D
            teacher_norm = np.asarray(teacher_norm).ravel()
            student_norm = np.asarray(student_norm).ravel()
            
            # Apply Dynamic Time Warping to align the two sequences
            # This handles different speech speeds
            # Ensure both inputs are definitely 1-D
            if teacher_norm.ndim != 1 or student_norm.ndim != 1:
                print(f"DEBUG: teacher_norm shape: {teacher_norm.shape}, student_norm shape: {student_norm.shape}")
                teacher_norm = teacher_norm.ravel()
                student_norm = student_norm.ravel()
            
            # Define custom distance function for scalar values
            def scalar_distance(x, y):
                """Distance function for scalar pitch values."""
                return abs(float(x) - float(y))
            
            # Convert to regular Python lists for fastdtw
            teacher_list = teacher_norm.tolist()
            student_list = student_norm.tolist()
            
            # Use custom distance function instead of euclidean
            distance, path = fastdtw(teacher_list, student_list, dist=scalar_distance)
            
            # Normalize distance by path length for comparability
            normalized_distance = distance / len(path)
            
            # Extract aligned indices
            path_teacher, path_student = zip(*path)
            
            # Analysis metrics
            analysis = {
                'dtw_distance': float(normalized_distance),
                'teacher_points': len(teacher_pitch_trimmed),
                'student_points': len(student_pitch_trimmed),
                'teacher_original_length': len(teacher_pitch),
                'student_original_length': len(student_pitch),
                'alignment_quality': self._calculate_alignment_quality(
                    teacher_norm[list(path_teacher)],
                    student_norm[list(path_student)]
                )
            }
            
            # Generate plot if requested
            fig = None
            if plot:
                fig = self._create_pitch_plot(
                    teacher_norm, student_norm,
                    path_teacher, path_student,
                    normalized_distance
                )
            
            return fig, normalized_distance, analysis
            
        except Exception as e:
            print(f"Intonation comparison error: {e}")
            return None, 100.0, {'error': str(e)}
    
    def _calculate_alignment_quality(self, aligned_teacher: np.ndarray, aligned_student: np.ndarray) -> float:
        """
        Calculate how well student's pitch matches teacher's after DTW alignment.
        
        Returns:
            Score from 0-100 (100 = perfect match)
        """
        if len(aligned_teacher) == 0:
            return 0.0
        
        # Calculate correlation coefficient
        correlation = np.corrcoef(aligned_teacher, aligned_student)[0, 1]
        
        # Convert to 0-100 scale
        # correlation ranges from -1 to 1, we want 0 to 100
        score = ((correlation + 1) / 2) * 100
        
        return max(0.0, min(100.0, score))
    
    def _create_pitch_plot(
        self,
        teacher_norm: np.ndarray,
        student_norm: np.ndarray,
        path_teacher: tuple,
        path_student: tuple,
        distance: float
    ) -> plt.Figure:
        """
        Create matplotlib visualization of pitch comparison.
        
        Returns:
            Matplotlib figure object
        """
        fig, ax = plt.subplots(figsize=(12, 4))
        
        # Plot aligned pitch contours
        time_teacher = np.arange(len(teacher_norm))
        time_student = np.arange(len(student_norm))
        
        # Plot teacher's pitch
        ax.plot(
            time_teacher[list(path_teacher)],
            teacher_norm[list(path_teacher)],
            label='Teacher (Correct Intonation)',
            color='#28a745',
            linewidth=2.5,
            alpha=0.8
        )
        
        # Plot student's pitch
        ax.plot(
            time_student[list(path_student)],
            student_norm[list(path_student)],
            label='Your Pronunciation',
            color='#fd7e14',
            linestyle='--',
            linewidth=2.5,
            alpha=0.8
        )
        
        # Styling
        ax.set_title(
            f'Intonation Pattern Match (DTW Distance: {distance:.2f})',
            fontsize=14,
            fontweight='bold',
            pad=15
        )
        ax.set_xlabel('Time (normalized)', fontsize=11)
        ax.set_ylabel('Pitch (normalized)', fontsize=11)
        ax.legend(loc='upper right', fontsize=10, framealpha=0.9)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        # Add interpretation text
        if distance < 0.5:
            interpretation = "✅ Excellent intonation match!"
        elif distance < 1.0:
            interpretation = "👍 Good intonation, minor differences"
        elif distance < 2.0:
            interpretation = "⚠️ Intonation needs work - try to match the melody"
        else:
            interpretation = "❌ Very different intonation - listen carefully to the ups and downs"
        
        ax.text(
            0.02, 0.98, interpretation,
            transform=ax.transAxes,
            fontsize=10,
            verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5)
        )
        
        plt.tight_layout()
        return fig
    
    def get_intonation_feedback(self, distance: float, analysis: dict) -> dict:
        """
        Generate user-friendly feedback based on DTW distance and analysis.
        
        Args:
            distance: Normalized DTW distance
            analysis: Analysis metrics dict
            
        Returns:
            Feedback dictionary with message, color, and tips
        """
        alignment_quality = analysis.get('alignment_quality', 0)
        
        if distance < 0.5 and alignment_quality > 85:
            return {
                'emoji': '🎵',
                'message': 'Perfect intonation!',
                'color': '#28a745',
                'tip': 'Your pitch pattern matches the native speaker excellently! The melody is spot-on.',
                'score': 100
            }
        elif distance < 1.0 and alignment_quality > 70:
            return {
                'emoji': '🎶',
                'message': 'Good intonation',
                'color': '#20c997',
                'tip': 'Your intonation is mostly correct. Small improvements in stress patterns will make it perfect.',
                'score': 85
            }
        elif distance < 2.0 and alignment_quality > 50:
            return {
                'emoji': '📊',
                'message': 'Needs improvement',
                'color': '#ffc107',
                'tip': 'Your pitch is too flat or the stress is in the wrong places. Listen to where the voice goes up and down.',
                'score': 60
            }
        else:
            return {
                'emoji': '📉',
                'message': 'Work on intonation',
                'color': '#fd7e14',
                'tip': 'Try to mimic the melody of the sentence. Dutch has specific rise and fall patterns in questions and statements.',
                'score': 30
            }


# Global instance for caching
_global_intonation_engine: Optional[IntonationEngine] = None


def get_intonation_engine() -> IntonationEngine:
    """Get or create global intonation engine (singleton pattern)."""
    global _global_intonation_engine
    
    if _global_intonation_engine is None:
        _global_intonation_engine = IntonationEngine()
    
    return _global_intonation_engine


def is_intonation_available() -> bool:
    """Check if intonation analysis dependencies are available."""
    return PARSELMOUTH_AVAILABLE and DTW_AVAILABLE
