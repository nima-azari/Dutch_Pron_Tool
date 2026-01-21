"""
Pronunciation Accuracy Scorer
Compares user transcription with target text and provides colored feedback.
"""

import difflib
import re
from typing import List, Tuple
from rapidfuzz import fuzz


class PronunciationScorer:
    """Scores pronunciation accuracy and generates colored feedback."""
    
    def __init__(self, fuzzy_threshold: int = 80):
        """
        Initialize the scorer (stricter threshold).
        
        Args:
            fuzzy_threshold: Minimum fuzzy match score (0-100) to consider words equivalent
                            Default: 80 (stricter than before)
        """
        self.fuzzy_threshold = fuzzy_threshold
    
    def normalize_text(self, text: str) -> str:
        """
        Normalize text for comparison.
        
        Args:
            text: Input text
            
        Returns:
            Normalized lowercase text with punctuation removed
        """
        # Convert to lowercase
        text = text.lower()
        # Remove punctuation except apostrophes
        text = re.sub(r"[^\w\s']", "", text)
        # Normalize whitespace
        text = " ".join(text.split())
        return text
    
    def check_compound_word_match(self, target_words: List[str], transcription_words: List[str]) -> bool:
        """
        Check if transcription words combined match a compound target word.
        For example: "goedemorgen" vs "goede morgen"
        
        Args:
            target_words: Target word(s)
            transcription_words: Transcribed word(s)
            
        Returns:
            True if they match when combined
        """
        target_combined = "".join(target_words)
        transcription_combined = "".join(transcription_words)
        
        # Check if combined forms match or are very similar
        if target_combined == transcription_combined:
            return True
        
        # Check fuzzy match on combined form
        similarity = fuzz.ratio(target_combined, transcription_combined)
        return similarity >= self.fuzzy_threshold
    
    def fuzzy_match(self, word1: str, word2: str) -> bool:
        """
        Check if two words are similar enough using fuzzy matching.
        
        Args:
            word1: First word
            word2: Second word
            
        Returns:
            True if words are similar enough
        """
        if word1 == word2:
            return True
        
        # Use Levenshtein ratio for similarity
        similarity = fuzz.ratio(word1, word2)
        return similarity >= self.fuzzy_threshold
    
    def get_word_diff(self, target: str, transcription: str) -> List[Tuple[str, str, str]]:
        """
        Compare target and transcription word by word.
        
        Args:
            target: The correct text
            transcription: What the user said (transcribed)
            
        Returns:
            List of tuples: (word, status, original_target_word)
            status: 'correct', 'incorrect', 'missing', 'extra'
        """
        target_normalized = self.normalize_text(target)
        transcription_normalized = self.normalize_text(transcription)
        
        target_words = target_normalized.split()
        transcription_words = transcription_normalized.split()
        
        # Use SequenceMatcher to align words
        matcher = difflib.SequenceMatcher(None, target_words, transcription_words)
        
        result = []
        
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'equal':
                # Words match exactly
                for idx in range(i1, i2):
                    result.append((target_words[idx], 'correct', target_words[idx]))
            
            elif tag == 'replace':
                # Words were substituted - check fuzzy match
                target_segment = target_words[i1:i2]
                transcription_segment = transcription_words[j1:j2]
                
                # Check if this is a compound word situation (e.g., "goedemorgen" vs "goede morgen")
                if self.check_compound_word_match(target_segment, transcription_segment):
                    # Mark all as correct
                    for word in transcription_segment:
                        result.append((word, 'correct', ' '.join(target_segment)))
                # Try to match words one-by-one if segments are same length
                elif len(target_segment) == len(transcription_segment):
                    for t_word, tr_word in zip(target_segment, transcription_segment):
                        if self.fuzzy_match(t_word, tr_word):
                            result.append((tr_word, 'correct', t_word))
                        else:
                            result.append((tr_word, 'incorrect', t_word))
                else:
                    # Different lengths - check compound match again
                    if self.check_compound_word_match(target_segment, transcription_segment):
                        for word in transcription_segment:
                            result.append((word, 'correct', ' '.join(target_segment)))
                    else:
                        # Mark all as incorrect
                        for t_word in target_segment:
                            result.append((t_word, 'missing', t_word))
                        for tr_word in transcription_segment:
                            result.append((tr_word, 'extra', tr_word))
            
            elif tag == 'delete':
                # Words missing from transcription
                for idx in range(i1, i2):
                    result.append((target_words[idx], 'missing', target_words[idx]))
            
            elif tag == 'insert':
                # Extra words in transcription
                for idx in range(j1, j2):
                    result.append((transcription_words[idx], 'extra', transcription_words[idx]))
        
        return result
    
    def calculate_accuracy(self, target: str, transcription: str) -> float:
        """
        Calculate pronunciation accuracy as a percentage using fuzzy matching.
        
        Args:
            target: The correct text
            transcription: What the user said
            
        Returns:
            Accuracy score (0-100)
        """
        target_normalized = self.normalize_text(target)
        transcription_normalized = self.normalize_text(transcription)
        
        if not target_normalized:
            return 100.0
        
        if not transcription_normalized:
            return 0.0
        
        # Use multiple fuzzy matching metrics and combine them
        # 1. Overall string similarity (Levenshtein ratio)
        overall_similarity = fuzz.ratio(target_normalized, transcription_normalized)
        
        # 2. Token set ratio (ignores word order, good for compound words)
        token_set_similarity = fuzz.token_set_ratio(target_normalized, transcription_normalized)
        
        # 3. Partial ratio (finds best matching substring)
        partial_similarity = fuzz.partial_ratio(target_normalized, transcription_normalized)
        
        # 4. Word-by-word accuracy from diff
        diff = self.get_word_diff(target, transcription)
        target_words = target_normalized.split()
        word_accuracy = 0.0
        if target_words:
            correct_words = sum(1 for _, status, _ in diff if status == 'correct')
            word_accuracy = (correct_words / len(target_words)) * 100
        
        # Stricter weighted combination:
        # - 50% word accuracy (strict word-by-word matching) - INCREASED
        # - 30% overall similarity (how close the whole thing sounds)
        # - 15% token set (handles word order and compound words) - REDUCED
        # - 5% partial (minimal credit for parts) - REDUCED
        final_score = (
            word_accuracy * 0.5 +
            overall_similarity * 0.3 +
            token_set_similarity * 0.15 +
            partial_similarity * 0.05
        )
        
        # Cap at 100% (prevent scores over 100)
        final_score = min(100.0, final_score)
        
        # Apply penalty for missing or extra words
        missing_words = sum(1 for _, status, _ in diff if status == 'missing')
        extra_words = sum(1 for _, status, _ in diff if status == 'extra')
        incorrect_words = sum(1 for _, status, _ in diff if status == 'incorrect')
        
        # Penalize: -5% per missing word, -3% per extra word, -7% per incorrect word
        penalty = (missing_words * 5) + (extra_words * 3) + (incorrect_words * 7)
        final_score = max(0.0, final_score - penalty)
        
        return round(final_score, 1)
    
    def get_score_interpretation(self, accuracy: float) -> dict:
        """
        Get interpretation and feedback based on accuracy score (stricter thresholds).
        
        Args:
            accuracy: Accuracy percentage (capped at 100)
            
        Returns:
            Dictionary with emoji, message, and tip
        """
        # Ensure accuracy is capped
        accuracy = min(100.0, accuracy)
        
        if accuracy >= 98:
            return {
                'emoji': '🎉',
                'message': 'Perfect!',
                'color': '#28a745',
                'tip': 'Excellent pronunciation! You sound like a native!'
            }
        elif accuracy >= 90:
            return {
                'emoji': '⭐',
                'message': 'Excellent!',
                'color': '#28a745',
                'tip': 'Great job! Very clear pronunciation.'
            }
        elif accuracy >= 75:
            return {
                'emoji': '👍',
                'message': 'Good job!',
                'color': '#20c997',
                'tip': 'Well done! Pay attention to the words marked in red/yellow.'
            }
        elif accuracy >= 60:
            return {
                'emoji': '👌',
                'message': 'Needs improvement',
                'color': '#ffc107',
                'tip': 'You\'re getting there! Focus on pronouncing each word clearly.'
            }
        elif accuracy >= 40:
            return {
                'emoji': '💪',
                'message': 'Keep trying!',
                'color': '#fd7e14',
                'tip': 'Practice more! Listen carefully to the correct pronunciation and repeat.'
            }
        else:
            return {
                'emoji': '📚',
                'message': 'Keep learning!',
                'color': '#dc3545',
                'tip': 'Listen carefully to the correct pronunciation and try again. Take your time!'
            }
    
    def generate_html_feedback(self, target: str, transcription: str) -> str:
        """
        Generate HTML feedback with colored words.
        
        Args:
            target: The correct text
            transcription: What the user said
            
        Returns:
            HTML string with colored feedback
        """
        diff = self.get_word_diff(target, transcription)
        
        html_parts = []
        
        for word, status, target_word in diff:
            if status == 'correct':
                html_parts.append(f'<span style="color: #28a745; font-weight: bold;">{word}</span>')
            elif status == 'incorrect':
                html_parts.append(
                    f'<span style="color: #dc3545; font-weight: bold; text-decoration: line-through;">'
                    f'{word}</span> '
                    f'<span style="color: #6c757d; font-size: 0.9em;">({target_word})</span>'
                )
            elif status == 'missing':
                html_parts.append(
                    f'<span style="color: #ffc107; font-weight: bold; font-style: italic;">'
                    f'[{target_word}]</span>'
                )
            elif status == 'extra':
                html_parts.append(
                    f'<span style="color: #fd7e14; font-weight: bold;">+{word}</span>'
                )
        
        return ' '.join(html_parts)
    
    def get_feedback_summary(self, target: str, transcription: str) -> dict:
        """
        Get comprehensive feedback including accuracy, diff, and HTML.
        
        Args:
            target: The correct text
            transcription: What the user said
            
        Returns:
            Dictionary with accuracy, html_feedback, and word_diff
        """
        accuracy = self.calculate_accuracy(target, transcription)
        html_feedback = self.generate_html_feedback(target, transcription)
        word_diff = self.get_word_diff(target, transcription)
        
        return {
            'accuracy': accuracy,
            'html_feedback': html_feedback,
            'word_diff': word_diff,
            'target_normalized': self.normalize_text(target),
            'transcription_normalized': self.normalize_text(transcription)
        }
