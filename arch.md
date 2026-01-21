This is a robust and practical high-level design for a Dutch Pronunciation Trainer. Since you are targeting **A1 learners**, the system needs to be forgiving yet accurate, focusing on *intelligibility* rather than perfect native accent.

Here is the High-Level Software Architecture tailored for **Streamlit (Frontend)** and **Python (Backend)** using **Whisper** and **gTTS**.

### 1. High-Level Architecture Diagram

```mermaid
graph TD
    User((Learner))
    
    subgraph "Frontend Layer (Streamlit)"
        UI[User Interface]
        AudioRec[Audio Recorder Component]
        Visualizer[Text & Color Renderer]
    end

    subgraph "Application Logic Layer (Python)"
        Controller[App Controller / State Manager]
        PreProc[Audio Pre-processor]
        Scorer[Accuracy & Diff Engine]
    end

    subgraph "AI / Service Layer"
        TTS[Text-to-Speech Service]
        STT[Speech-to-Text Model]
    end

    %% Data Flow
    User <--> UI
    UI --> Controller
    Controller --> TTS
    TTS --> UI
    
    AudioRec --> PreProc
    PreProc --> STT
    STT --> Scorer
    Controller --> Scorer
    Scorer --> Visualizer

```

---

### 2. Component Breakdown

#### A. Frontend Layer (Streamlit)

Streamlit handles the user interaction and state. Since Streamlit is stateless by default, we rely heavily on `st.session_state`.

* **Practice Selector:** A dropdown to select A1 topics (e.g., "Greetings", "Numbers", "At the Supermarket").
* **Reference Audio Player:** Plays the correct Dutch pronunciation.
* **Audio Recorder:** Captures the user's voice.
* *Library Suggestion:* `streamlit-audiorec` or `st_audiorec`.


* **Feedback Display:** Renders the "Colored Diff" showing which words were said correctly (Green) vs. incorrectly (Red).

#### B. Application Logic Layer (Python)

This acts as the glue between the UI and the AI models.

* **Audio Pre-processor:** Converts the web-recorded audio (often `wav` or `webm`) into a format Whisper accepts (16kHz mono).
* **The Scorer (Diff Engine):** This is the core logic. It performs a **Sequence Match** between the *Target Text* and the *Transcribed Text*.
* **Metric Calculator:** Calculates a similarity score (0-100%) based on Levenshtein distance or Word Error Rate (WER).

#### C. AI / Service Layer

* **Text-to-Speech (TTS):**
* *Library:* `gTTS` (Google Text-to-Speech) or `edge-tts`.
* *Why:* Free, easy to implement in Python, and has decent Dutch (`nl`) support.


* **Speech-to-Text (STT):**
* *Library:* `faster-whisper` or `OpenAI Whisper`.
* *Model:* `whisper-small` or `whisper-base`.
* *Why:* Whisper is excellent at handling accents. If an A1 learner pronounces a word badly, Whisper will transcribe it phonetically or as a different word, which allows us to catch errors.



---

### 3. The "Coloring & Accuracy" Algorithm

To provide feedback by coloring, we cannot simply check if strings are equal. We need word-level alignment.

**The Logic Flow:**

1. **Target:** "Ik wil graag een kaasbroodje"
2. **User Says:** "Ik wil *graag* een *kaas...broot*"
3. **Whisper Transcribes:** "Ik wil graag een kaas brood" (Note: slight error on the last word).
4. **Comparison (SequenceMatcher):**
* We normalize both strings (lowercase, remove punctuation).
* We use Python's `difflib.SequenceMatcher`.


5. **Coloring Logic:**
* **Match:** Render word in <span style="color:green">**Green**</span>.
* **Replace/Delete:** Render word in <span style="color:red">**Red**</span> (User said it wrong).
* **Insert:** Render word in <span style="color:orange">**Orange**</span> (User added a word that wasn't there).



**Accuracy Metric:**


---

### 4. Data Flow Scenario

1. **Initialization:** App loads `practice_sentences.json`. User selects: *"Ik ben student."*
2. **Generation:** Python calls `gTTS("Ik ben student", lang='nl')`. Audio is saved to memory buffer and played in Streamlit.
3. **Recording:** User clicks "Record" and speaks.
4. **Processing:**
* Audio bytes sent to Python backend.
* `Whisper` model takes audio -> outputs string: *"Ik ben ... studant"*.


5. **Grading:**
* Target: `ik ben student`
* Input: `ik ben studant`
* Diff: `student`  `studant`.


6. **Visualization:**
* Streamlit renders Markdown: `Ik ben <span style='color:red'>student</span>` (implying the pronunciation was off).
* Score: **85%**.



---

### 5. Proposed Project Structure

To keep it clean, separate the View from the Logic.

```text
dutch-tutor/
├── main.py               # Streamlit entry point
├── requirements.txt      # Dependencies (streamlit, openai-whisper, gTTS, rapidfuzz)
├── utils/
│   ├── audio_processor.py # Handle format conversion
│   ├── tts_engine.py      # Wrapper for gTTS
│   └── stt_engine.py      # Wrapper for Whisper loading/inference
├── logic/
│   ├── scorer.py         # Levenshtein & Coloring logic
│   └── sentences.py      # A1 curriculum data
└── assets/               # Temp folder for audio files

```

### 6. Technical Considerations for A1 Learners

* **Latency:** Whisper models can be heavy.
* *Solution:* Use `faster-whisper` and the `tiny` or `base` model. Accuracy is sufficient for A1, and speed is crucial for UX.


* **Strictness:** A1 learners make mistakes.
* *Solution:* Implement a "Fuzzy Match" threshold. If the user says "Appel" and Whisper writes "Appe", count it as correct.



---

### Next Step

This architecture provides the blueprint.

**Would you like me to generate the `scorer.py` code specifically showing how to implement the "Coloring Logic" using `difflib` so you can visualize the feedback immediately?**