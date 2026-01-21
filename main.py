"""
Dutch Pronunciation Trainer
A Streamlit app for A1-level Dutch learners to practice pronunciation.
"""

import streamlit as st
import os
import sys
from audio_recorder_streamlit import audio_recorder

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from logic.sentences import get_all_topics, get_sentences_by_topic, get_random_sentence, get_difficulty_levels
from logic.scorer import PronunciationScorer
from utils.tts_engine import TTSEngine
from utils.stt_engine import get_stt_engine, transcribe_audio
from utils.nvidia_stt_engine import get_nvidia_stt_engine, is_nvidia_available
from utils.wav2vec2_engine import get_wav2vec2_engine, is_wav2vec2_available
from utils.intonation_engine import get_intonation_engine, is_intonation_available
from utils.audio_processor import AudioProcessor

# Page configuration
st.set_page_config(
    page_title="Dutch Pronunciation Trainer",
    page_icon="🇳🇱",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF6B35;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .target-sentence {
        font-size: 1.8rem;
        font-weight: bold;
        text-align: center;
        padding: 2rem;
        background: #f0f8ff;
        border-radius: 10px;
        margin: 1rem 0;
        color: #2c3e50;
    }
    .feedback-box {
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        background: #fff;
        border: 2px solid #ddd;
    }
    .score-excellent {
        color: #28a745;
        font-size: 2rem;
        font-weight: bold;
    }
    .score-good {
        color: #ffc107;
        font-size: 2rem;
        font-weight: bold;
    }
    .score-needs-work {
        color: #dc3545;
        font-size: 2rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    if 'current_sentence' not in st.session_state:
        st.session_state.current_sentence = None
    if 'current_topic' not in st.session_state:
        st.session_state.current_topic = None
    if 'current_difficulty' not in st.session_state:
        st.session_state.current_difficulty = "easy"
    if 'stt_model' not in st.session_state:
        st.session_state.stt_model = "whisper"  # "whisper", "whisperd", or "wav2vec2"
    if 'transcription' not in st.session_state:
        st.session_state.transcription = None
    if 'feedback' not in st.session_state:
        st.session_state.feedback = None
    if 'use_custom_text' not in st.session_state:
        st.session_state.use_custom_text = False
    if 'custom_text' not in st.session_state:
        st.session_state.custom_text = ""
    if 'tts_engine' not in st.session_state:
        st.session_state.tts_engine = TTSEngine(language='nl', slow=False)
    if 'scorer' not in st.session_state:
        st.session_state.scorer = PronunciationScorer(fuzzy_threshold=80)  # Stricter threshold
    if 'stt_loaded' not in st.session_state:
        st.session_state.stt_loaded = False
    if 'enable_v2' not in st.session_state:
        st.session_state.enable_v2 = False
    if 'reference_audio_path' not in st.session_state:
        st.session_state.reference_audio_path = None
    if 'user_audio_path' not in st.session_state:
        st.session_state.user_audio_path = None


def load_whisper_model():
    """Load Whisper model with progress indicator."""
    if not st.session_state.stt_loaded or st.session_state.stt_model != "whisper":
        try:
            with st.spinner("Loading Whisper AI model... This may take a moment and requires internet connection!"):
                stt = get_stt_engine(model_size="base")
                stt.load_model()
                st.session_state.stt_loaded = True
                st.session_state.stt_model = "whisper"
            st.success("✅ Whisper model loaded successfully!")
        except Exception as e:
            error_msg = str(e)
            if "SSL" in error_msg or "CERTIFICATE" in error_msg:
                st.error("❌ SSL Certificate Error. Please run this command in terminal and restart the app:")
                st.code("/Applications/Python*/Install\\ Certificates.command", language="bash")
                st.info("Or download the model manually from: https://openaipublic.azureedge.net/main/whisper/models/")
            else:
                st.error(f"❌ Error loading model: {error_msg}")
            st.session_state.stt_loaded = False


def load_whisperd_model():
    """Load WhisperD-NL model with progress indicator."""
    if not st.session_state.stt_loaded or st.session_state.stt_model != "whisperd":
        try:
            with st.spinner("Loading WhisperD-NL model... This may take a moment and requires internet connection!"):
                stt = get_nvidia_stt_engine()
                stt.load_model()
                st.session_state.stt_loaded = True
                st.session_state.stt_model = "whisperd"
            st.success("✅ WhisperD-NL model loaded successfully!")
        except ImportError as e:
            error_msg = str(e)
            st.error("❌ transformers, torch, and soundfile are required for this model")
            st.code("venv/bin/pip install transformers torch soundfile", language="bash")
            st.warning("⚠️ Note: This may take a few minutes to install (~3GB total).")
            st.session_state.stt_loaded = False
        except Exception as e:
            error_msg = str(e)
            st.error(f"❌ Error loading WhisperD-NL model")
            st.code(error_msg)
            st.info("💡 Try installing: pip install transformers torch soundfile")
            st.session_state.stt_loaded = False


def load_wav2vec2_model():
    """Load Wav2Vec2 model with progress indicator."""
    if not st.session_state.stt_loaded or st.session_state.stt_model != "wav2vec2":
        try:
            with st.spinner("Loading Wav2Vec2 model... This is the strict pronunciation model!"):
                stt = get_wav2vec2_engine()
                stt.load_model()
                st.session_state.stt_loaded = True
                st.session_state.stt_model = "wav2vec2"
            st.success("✅ Wav2Vec2 model loaded successfully!")
            st.info("⚠️ This model is STRICT - it maps audio literally to text without context guessing.")
        except ImportError as e:
            error_msg = str(e)
            st.error("❌ transformers, torch, and soundfile are required for this model")
            st.code("venv/bin/pip install transformers torch soundfile", language="bash")
            st.session_state.stt_loaded = False
        except Exception as e:
            error_msg = str(e)
            st.error(f"❌ Error loading Wav2Vec2 model")
            st.code(error_msg)
            st.info("💡 Try installing: pip install transformers torch soundfile")
            st.session_state.stt_loaded = False


def main():
    """Main application."""
    initialize_session_state()
    
    # Header
    st.markdown('<div class="main-header">🇳🇱 Dutch Pronunciation Trainer</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Practice your Dutch pronunciation for A1 level</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Practice mode selection
        practice_mode = st.radio(
            "Practice Mode:",
            options=["Predefined Sentences", "Custom Text"],
            index=0 if not st.session_state.use_custom_text else 1,
            horizontal=True
        )
        st.session_state.use_custom_text = (practice_mode == "Custom Text")
        
        st.divider()
        
        if not st.session_state.use_custom_text:
            # Difficulty selection
            difficulty_labels = {
                "easy": "🟢 Easy (1-3 words)",
                "medium": "🟡 Medium (4-6 words)",
                "hard": "🔴 Hard (7+ words)"
            }
            
            selected_difficulty = st.radio(
                "Difficulty Level:",
                options=["easy", "medium", "hard"],
                format_func=lambda x: difficulty_labels[x],
                index=["easy", "medium", "hard"].index(st.session_state.current_difficulty),
                horizontal=False
            )
            st.session_state.current_difficulty = selected_difficulty
            
            st.divider()
            
            # Topic selection
            topics = get_all_topics()
            selected_topic = st.selectbox(
                "Choose a topic:",
                topics,
                index=0 if not st.session_state.current_topic else topics.index(st.session_state.current_topic)
            )
        else:
            selected_topic = None
            selected_difficulty = None
        
        # Slow speech toggle
        slow_speech = st.checkbox("🐌 Slow pronunciation", value=False)
        st.session_state.tts_engine.set_speed(slow_speech)
        
        # Model settings
        st.divider()
        st.subheader("🤖 AI Model")
        
        # Check model availability
        whisperd_disabled = not is_nvidia_available()
        wav2vec2_disabled = not is_wav2vec2_available()
        
        # Model selection
        model_options = ["whisper"]
        if not whisperd_disabled:
            model_options.append("whisperd")
        if not wav2vec2_disabled:
            model_options.append("wav2vec2")
        
        model_choice = st.radio(
            "Speech Recognition Model:",
            options=model_options,
            format_func=lambda x: {
                "whisper": "🌐 Whisper (Forgiving - Good for beginners)",
                "whisperd": "🇳🇱 WhisperD-NL (Balanced - Dutch optimized)",
                "wav2vec2": "🎯 Wav2Vec2 (Strict - Advanced learners)"
            }[x],
            help="Whisper: Forgiving, uses context. WhisperD-NL: Dutch-tuned. Wav2Vec2: STRICT literal matching - punishes bad pronunciation!"
        )
        
        # Show info for disabled models
        if whisperd_disabled and model_choice == "whisperd":
            st.warning("⚠️ **WhisperD-NL requires transformers**")
            st.code("pip install transformers torch soundfile", language="bash")
            st.info("💡 WhisperD-NL is based on Whisper Large v3, fine-tuned on Corpus Gesproken Nederlands.")
        
        if wav2vec2_disabled and model_choice == "wav2vec2":
            st.warning("⚠️ **Wav2Vec2 requires transformers**")
            st.code("pip install transformers torch soundfile", language="bash")
            st.info("💡 Wav2Vec2 uses CTC decoding - it's literal and strict!")
        
        # Load button
        if model_choice == "whisper":
            if st.button("Load Whisper Model"):
                load_whisper_model()
        elif model_choice == "whisperd":
            if st.button("Load WhisperD-NL Model", disabled=whisperd_disabled):
                load_whisperd_model()
        else:  # wav2vec2
            if st.button("Load Wav2Vec2 Model", disabled=wav2vec2_disabled):
                load_wav2vec2_model()
        
        # Status display
        model_status = "❌ Not loaded"
        if st.session_state.stt_loaded:
            if st.session_state.stt_model == "whisper":
                model_status = "✅ Whisper Loaded"
            elif st.session_state.stt_model == "whisperd":
                model_status = "✅ WhisperD-NL Loaded"
            elif st.session_state.stt_model == "wav2vec2":
                model_status = "✅ Wav2Vec2 Loaded (STRICT)"
        
        st.info(f"Status: {model_status}")
        
        if not st.session_state.stt_loaded:
            st.warning("⚠️ You need to load a model before recording!")
        
        # V2 Features Toggle
        st.divider()
        st.subheader("🔬 Advanced Analysis (V2)")
        
        if is_intonation_available():
            st.session_state.enable_v2 = st.checkbox(
                "Enable Intonation Analysis",
                value=st.session_state.enable_v2,
                help="Analyzes your pitch pattern/melody (requires recording)"
            )
            if st.session_state.enable_v2:
                st.success("✅ Pitch analysis enabled")
        else:
            st.warning("⚠️ V2 features require additional packages")
            st.code("pip install praat-parselmouth fastdtw matplotlib", language="bash")
        
        # Instructions
        st.divider()
        st.subheader("📖 How to use")
        st.markdown("""
        1. Select difficulty level
        2. Select a topic
        3. Click 'New Sentence' 
        4. Listen to the audio
        5. Record yourself
        6. Get instant feedback!
        
        **Color Legend:**
        - 🟢 **Green**: Correct
        - 🔴 **Red**: Incorrect
        - 🟡 **Yellow**: Missing
        - 🟠 **Orange**: Extra word
        """)
    
    # Main content
    if st.session_state.use_custom_text:
        # Custom text mode
        st.subheader("✏️ Enter Your Own Dutch Text")
        
        custom_input = st.text_area(
            "Type or paste Dutch text to practice:",
            value=st.session_state.custom_text,
            height=100,
            placeholder="Bijvoorbeeld: Ik wil graag een kopje koffie.",
            help="Enter any Dutch text you want to practice pronouncing"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Use This Text", type="primary", use_container_width=True):
                if custom_input.strip():
                    st.session_state.custom_text = custom_input.strip()
                    st.session_state.current_sentence = custom_input.strip()
                    st.session_state.transcription = None
                    st.session_state.feedback = None
                    st.rerun()
                else:
                    st.warning("Please enter some text first!")
        
        with col2:
            if st.button("🗑️ Clear Text", use_container_width=True):
                st.session_state.custom_text = ""
                st.session_state.current_sentence = None
                st.session_state.transcription = None
                st.session_state.feedback = None
                st.rerun()
    else:
        # Predefined sentences mode
        col1, col2 = st.columns([2, 1])
        
        with col1:
            if st.button("🎲 New Sentence", type="primary", use_container_width=True):
                st.session_state.current_topic = selected_topic
                st.session_state.current_difficulty = selected_difficulty
                sentences = get_sentences_by_topic(selected_topic, selected_difficulty)
                if sentences:
                    st.session_state.current_sentence = get_random_sentence(selected_topic, selected_difficulty)
                    st.session_state.transcription = None
                    st.session_state.feedback = None
                    st.rerun()
        
        with col2:
            if st.button("🔄 Same Sentence", use_container_width=True):
                st.session_state.transcription = None
                st.session_state.feedback = None
    
    # Display current sentence
    if st.session_state.current_sentence:
        st.markdown(
            f'<div class="target-sentence">{st.session_state.current_sentence}</div>',
            unsafe_allow_html=True
        )
        
        # Generate and play reference audio
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            if st.button("🔊 Play Correct Pronunciation", use_container_width=True):
                with st.spinner("Generating audio..."):
                    # Generate reference audio
                    audio_bytes = st.session_state.tts_engine.generate_audio(
                        st.session_state.current_sentence
                    )
                    st.audio(audio_bytes, format="audio/mp3")
                    
                    # Store reference audio for V2 analysis
                    if st.session_state.enable_v2:
                        import tempfile
                        temp_ref = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
                        temp_ref.write(audio_bytes)
                        temp_ref.close()
                        st.session_state.reference_audio_path = temp_ref.name
        
        st.divider()
        
        # Recording section
        st.subheader("🎤 Your Turn!")
        st.write("Click below to record yourself saying the sentence:")
        
        audio_bytes = audio_recorder(
            text="Click to record",
            recording_color="#e74c3c",
            neutral_color="#3498db",
            icon_name="microphone",
            icon_size="3x"
        )
        
        if audio_bytes:
            st.audio(audio_bytes, format="audio/wav")
            
            # Process the recording
            if st.button("✨ Check My Pronunciation", type="primary", use_container_width=True):
                # Ensure model is loaded
                if not st.session_state.stt_loaded:
                    st.error("❌ Please load an AI model first from the sidebar!")
                else:
                    with st.spinner("Analyzing your pronunciation..."):
                        # Validate audio
                        processor = AudioProcessor()
                        is_valid, message = processor.validate_audio(audio_bytes)
                        
                        if not is_valid:
                            st.error(f"❌ {message}")
                        else:
                            # Process audio
                            temp_path = processor.normalize_for_whisper(audio_bytes)
                            
                            # Store user audio path for V2
                            st.session_state.user_audio_path = temp_path
                            
                            try:
                                # Transcribe using selected model
                                if st.session_state.stt_model == "whisper":
                                    stt = get_stt_engine()
                                    result = stt.transcribe(temp_path, language="nl")
                                elif st.session_state.stt_model == "whisperd":
                                    stt = get_nvidia_stt_engine()
                                    result = stt.transcribe(temp_path, language="nl")
                                else:  # wav2vec2
                                    stt = get_wav2vec2_engine()
                                    result = stt.transcribe(temp_path, language="nl")
                                
                                st.session_state.transcription = result['text']
                                
                                # Score
                                st.session_state.feedback = st.session_state.scorer.get_feedback_summary(
                                    st.session_state.current_sentence,
                                    st.session_state.transcription
                                )
                                
                            except Exception as e:
                                st.error(f"❌ Analysis error: {e}")
                            # Note: Don't cleanup temp_path here if V2 is enabled
        
        # Display feedback
        if st.session_state.feedback:
            st.divider()
            st.subheader("📊 Your Results")
            
            feedback = st.session_state.feedback
            accuracy = feedback['accuracy']
            
            # Get score interpretation
            interpretation = st.session_state.scorer.get_score_interpretation(accuracy)
            
            # Score display
            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.markdown(
                    f'<div style="color: {interpretation["color"]}; font-size: 2rem; font-weight: bold;">'
                    f'{interpretation["emoji"]} {accuracy}%</div>',
                    unsafe_allow_html=True
                )
                st.write(f"**{interpretation['message']}**")
            
            with col2:
                st.write("**What we heard:**")
                st.info(st.session_state.transcription)
            
            # Detailed feedback
            st.markdown('<div class="feedback-box">', unsafe_allow_html=True)
            st.write("**Detailed Feedback:**")
            st.markdown(feedback['html_feedback'], unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Helpful tip
            st.info(f"💡 **Tip:** {interpretation['tip']}")
            
            # V2: Intonation Analysis
            if st.session_state.enable_v2 and st.session_state.reference_audio_path and st.session_state.user_audio_path:
                st.divider()
                st.subheader("🎵 Intonation Analysis (V2)")
                
                try:
                    with st.spinner("Analyzing pitch patterns..."):
                        intonation_engine = get_intonation_engine()
                        fig, distance, analysis = intonation_engine.compare_intonation(
                            st.session_state.reference_audio_path,
                            st.session_state.user_audio_path,
                            plot=True
                        )
                        
                        if fig is not None:
                            st.pyplot(fig)
                            
                            # Display intonation feedback
                            intonation_feedback = intonation_engine.get_intonation_feedback(distance, analysis)
                            
                            col1, col2 = st.columns([1, 2])
                            with col1:
                                st.markdown(
                                    f'<div style="color: {intonation_feedback["color"]}; font-size: 1.5rem; font-weight: bold;">'
                                    f'{intonation_feedback["emoji"]} {intonation_feedback["score"]}%</div>',
                                    unsafe_allow_html=True
                                )
                                st.write(f"**{intonation_feedback['message']}**")
                            
                            with col2:
                                st.info(f"🎶 {intonation_feedback['tip']}")
                            
                            # Technical details in expander
                            with st.expander("🔬 Technical Details"):
                                st.json(analysis)
                        else:
                            st.warning("⚠️ Could not analyze intonation from audio")
                            
                except Exception as e:
                    st.error(f"❌ Intonation analysis error: {e}")
            elif st.session_state.enable_v2:
                st.info("🔊 Play the correct pronunciation first, then record to enable intonation analysis")
    
    else:
        # Welcome message
        st.info("👆 Click 'New Sentence' to start practicing!")
        
        st.markdown("""
        ### Welcome to the Dutch Pronunciation Trainer! 🎓
        
        This app helps you improve your Dutch pronunciation through:
        - ✅ Real-time feedback on your pronunciation
        - 🎯 A1-level sentences organized by topic
        - 🎧 Reference audio with native pronunciation
        - 🤖 AI-powered speech recognition
        
        **Get started by clicking the 'New Sentence' button above!**
        """)


if __name__ == "__main__":
    main()
