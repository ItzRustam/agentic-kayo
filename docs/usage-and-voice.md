# Using Kayo & Voice Features

Agentic Kayo provides a unified Streamlit web interface (`src/ui/interface.py`) supporting both text chat and browser-based voice interaction.

---

## Interface Layout

### Sidebar Controls

On the left sidebar, you will find:

- **Voice Settings**:
  - **Voice Responses (Edge TTS)** *(default: ON)* — Automatically synthesizes an MP3 voice reply for every assistant response.
  - **Review Voice Transcripts** *(default: OFF)* — When enabled, transcribed speech appears in an editable text box with **Send** and **Discard** buttons instead of submitting immediately.
- **System Status**:
  - **User**: Name loaded from `user_info.json` (or `Unnamed`).
  - **LLM Model**: Active `MODEL` identifier.
  - **STT Model**: `whisper-large-v3-turbo` (Groq).
  - **Tool Steps Limit**: Active `MAX_AGENT_STEPS` value.
  - Displays a warning if `GROQ_API_KEY` is missing.
- **Clear Conversation**: Clears chat history, any pending reviewed transcript, and audio deduplication state.

---

## Text Chat

1. Type your question or request into the bottom chat input (`Type your message to Kayo...`) and press **Enter**.
2. Kayo processes your request (calling tools if needed) and displays the response in the chat stream.
3. If **Voice Responses (Edge TTS)** is enabled, an inline audio player appears beneath the assistant's reply.
4. If **Voice Responses** was disabled when the message was generated, you can still click **Play Voice** under any assistant message to synthesize speech on demand.

> **Conversation Memory Note:** In the current architecture (`src/agent/orchestrator.py`), the UI keeps the visual chat history on screen, while each `run_kayo(query)` call starts a fresh single-turn agent message list (`[system_prompt, HumanMessage(content=query)]`) to save tokens. Include relevant context directly in your prompt when asking follow-up questions.

---

## Voice Input (Groq Whisper STT)

1. Ensure `GROQ_API_KEY` is configured in `.env` or Streamlit Secrets.
2. Click the **Record Voice Message** microphone widget (`st.audio_input`) above the chat bar and grant microphone permission in your browser.
3. Speak your prompt and stop recording.
4. Kayo hashes the audio bytes (SHA-256) to prevent duplicate submissions across Streamlit reruns and sends the recording to Groq Whisper (`whisper-large-v3-turbo`, English).
5. Depending on **Review Voice Transcripts**:
   - **OFF**: The transcript is submitted immediately as a user message.
   - **ON**: An editable **Review Speech Transcription** box appears. Edit the text if needed, then click **Send** or **Discard**.

---

## Voice Output (Edge TTS)

- Synthesizes speech using `edge-tts` (`src/voices/tts.py`) with:
  - Voice: `en-US-GuyNeural`
  - Rate: `+30%`
  - Pitch: `-20Hz`
- Audio is generated in memory as MP3 bytes and played in the browser using `st.audio(..., format="audio/mp3")`.
- If Edge TTS fails (for example, when offline), Kayo still shows the text response without crashing and shows a warning only if you explicitly click **Play Voice**.
