# Voice Implementation: Testing & Verification Guide

## A. Current Voice Implementation Status

### ✅ What Exists and Works

**End-to-End Voice Stack (Verified)**
```
Frontend Chat Page
    ↓ (uses VoiceWidget component)
Voice Widget UI
    ↓ (calls via workspace-api.ts)
Go Backend (`/v1/voice/stt` & `/v1/voice/tts`)
    ↓ (delegates to aiClient)
FastAPI AI Service (`/ai/v1/voice/stt` & `/ai/v1/voice/tts`)
    ↓ (uses local providers)
Local Providers (pocketsphinx STT + pyttsx3 TTS)
```

**Implementation Details**
- **STT (Speech-to-Text)**: Uses pocketsphinx via speech_recognition library
- **TTS (Text-to-Speech)**: Uses pyttsx3 (cross-platform, open-source)
- **Fallback**: Mock mode available when dependencies missing
- **Audio Format**: WAV (internally), base64-encoded in HTTP payloads
- **Provider Metadata**: Tracked and returned in responses

## B. .env Configuration (Recommended Setup)

Add these to your `.env` file at project root:

```bash
# LLM Provider (Google Gemini free tier)
AI_PROVIDER=google
AI_API_KEY=<your-gemini-api-key>
AI_MODEL=gemini-2.5-flash
AI_PROVIDER_FALLBACK=mock

# Voice Providers (local, free, no API key needed)
AI_STT_PROVIDER=local
AI_TTS_PROVIDER=local

# Database
DATABASE_URL=postgres://...  # your existing postgres URL

# API Service
AI_SERVICE_BASE_URL=http://localhost:8000

# JWT
JWT_SECRET=<your-jwt-secret>
JWT_TTL=168h

# Server
PORT=8080
ALLOWED_ORIGINS=http://localhost:3000
READ_TIMEOUT=30s
WRITE_TIMEOUT=30s
```

## C. How to Test STT (Speech-to-Text)

### Prerequisite: Install System Dependencies

On Windows:
```bash
pip install speechrecognition pocketsphinx
```

On macOS:
```bash
brew install python-3.14
pip install speechrecognition pocketsphinx
```

On Ubuntu/Linux:
```bash
apt-get install python3-dev libpulse-dev swig
pip install speechrecognition pocketsphinx
```

### Test Steps

1. **Start Services**
   ```bash
   # Terminal 1: FastAPI AI service
   cd apps/ai-service
   python -m uvicorn app.main:app --reload --port 8000

   # Terminal 2: Go API
   cd apps/api
   go run ./cmd/api/main.go

   # Terminal 3: Next.js Frontend
   cd apps/web
   npm run dev
   ```

2. **Open Chat Page**
   - Navigate to `http://localhost:3000/chat`
   - Login (if needed)

3. **Access Voice Widget**
   - Scroll down in the Chat composer section (above message input)
   - You should see "Voice Testing" panel with STT section

4. **Test STT**
   - Click "Start Recording" button
   - Speak clearly into microphone (e.g., "What is the differential diagnosis for chest pain?")
   - Click "Stop Recording"
   - Wait for "Transcribing..." to complete
   - **Expected Result**: Transcript appears in the "Transcript:" box below

5. **Verify in Logs**
   - FastAPI logs should show: `speech-to-text request`
   - Go logs should show: `POST /v1/voice/stt`
   - Transcript should be visible on screen

### STT Troubleshooting

| Issue | Solution |
|-------|----------|
| "Microphone access denied" | Check browser permissions (chrome://flags -> #unsafely-treat-insecure-origin-as-secure) |
| "speechrecognition not found" | Run `pip install speechrecognition pocketsphinx` |
| Empty transcript | Speak louder/clearer; pocketsphinx works best with clear English |
| Provider error in response | Check FastAPI logs for missing dependencies; ensure pocketsphinx installed |

## D. How to Test TTS (Text-to-Speech)

### Prerequisite: Install System Dependencies

On Windows:
```bash
pip install pyttsx3
```

On macOS:
```bash
pip install pyttsx3
```

On Ubuntu/Linux:
```bash
apt-get install espeak ffmpeg libespeak1
pip install pyttsx3
```

### Test Steps

1. **Services Running** (same as STT above)

2. **Open Chat Page** → Navigate to `http://localhost:3000/chat`

3. **Access Voice Widget** → Scroll to "Voice Testing" panel, find TTS section

4. **Test TTS**
   - Type text in the textarea (e.g., "The patient presented with acute onset dyspnea")
   - Click "Synthesize & Play" button
   - Wait for audio to be generated and play automatically
   - **Expected Result**: Audio plays through speakers/headphones

5. **Manual Playback**
   - After synthesis, "Replay" button appears
   - Click "Replay" to hear the audio again

6. **Verify in Logs**
   - FastAPI logs should show: `text-to-speech request`
   - Go logs should show: `POST /v1/voice/tts`
   - Audio should play without errors

### TTS Troubleshooting

| Issue | Solution |
|-------|----------|
| "pyttsx3 not found" | Run `pip install pyttsx3` |
| No audio output | Check system volume; verify speakers connected |
| Audio plays but very slow | Increase sample_rate in request (default 22050 Hz) |
| Provider error | Check FastAPI logs; ensure pyttsx3 installed and audio system available |

## E. End-to-End Integration Test

Test the complete flow: transcribe voice → use transcript in chat → get text response → play audio response

### Steps

1. Start all three services (FastAPI, Go API, Next.js)
2. Navigate to Chat page
3. Click "Start Recording"
4. Say: "What is the clinical significance of creatinine clearance?"
5. Click "Stop Recording"
6. Wait for transcript
7. Copy the transcript into the message input field
8. Select an agent (try "Clinical Coach")
9. Click "Send Message"
10. Agent responds with text
11. In Voice Widget TTS section, paste part of the response
12. Click "Synthesize & Play"
13. **Expected**: Hear the agent's response read aloud

## F. Provider Path Verification

### To Confirm STT Provider

Make a curl request to Go backend:
```bash
curl -X POST http://localhost:8080/v1/voice/stt \
  -H "Authorization: Bearer <your-jwt-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "audio_base64": "UklGRiY...",
    "mime_type": "audio/wav"
  }'
```

Response should include:
```json
{
  "provider": "local-stt",
  "transcript": "...",
  "mode": "operational"
}
```

### To Confirm TTS Provider

```bash
curl -X POST http://localhost:8080/v1/voice/tts \
  -H "Authorization: Bearer <your-jwt-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Test audio output"
  }'
```

Response should include:
```json
{
  "provider": "local-tts",
  "audio_text": "Test audio output",
  "audio_base64": "UklGRiY...",
  "mode": "operational"
}
```

## G. Fallback & Mock Testing

### To Test Mock STT (when pocketsphinx unavailable)

1. Uninstall: `pip uninstall speechrecognition pocketsphinx -y`
2. Make STT request
3. Response will show:
   ```json
   {
     "provider": "mock-stt",
     "transcript": "Mock transcription",
     "mode": "placeholder"
   }
   ```

### To Test Mock TTS (when pyttsx3 unavailable)

1. Uninstall: `pip uninstall pyttsx3 -y`
2. Make TTS request
3. Response will show:
   ```json
   {
     "provider": "mock-tts",
     "audio_base64": "...",
     "mode": "placeholder"
   }
   ```

## H. Verification Checklist

- [ ] STT produces real transcripts (not placeholder mode)
- [ ] TTS produces playable audio (not placeholder mode)
- [ ] Google Gemini is used for agent responses (verify in logs: `AI_PROVIDER=google`, `AI_MODEL=gemini-2.5-flash`)
- [ ] Chat integration works (transcript → message → response → TTS)
- [ ] Both providers return "mode": "operational"
- [ ] No errors in FastAPI logs
- [ ] No errors in Go logs
- [ ] No browser console errors

## I. File Structure Summary

**Go Backend**
- `apps/api/internal/httpserver/handlers/voice.go` — Voice HTTP handlers
- `apps/api/internal/service/voice_service.go` — Voice service wrapper
- `apps/api/internal/clients/ai_service.go` — Updated with SpeechToText/TextToSpeech methods

**Frontend**
- `apps/web/src/components/voice-widget.tsx` — Complete voice UI component
- `apps/web/src/lib/workspace-api.ts` — speechToText() & textToSpeech() API wrappers
- `apps/web/src/app/chat/page.tsx` — Integrated VoiceWidget into chat

**FastAPI** (no changes; already complete)
- `apps/ai-service/app/api/routes.py` — `/ai/v1/voice/stt` & `/ai/v1/voice/tts` endpoints
- `apps/ai-service/app/services/voice_service.py` — Voice service
- `apps/ai-service/app/providers/local_voice.py` — LocalSTTProvider & LocalTTSProvider
- `apps/ai-service/app/runtime/service.py` — Integration with agent execution

## J. Known Limitations

1. **Pocketsphinx** is offline but less accurate than cloud services; works best with clear, formal English
2. **pyttsx3** has platform-specific voice availability; may have limited voice options on Linux
3. **Audio Recording** requires HTTPS in production; works on localhost via HTTP for testing
4. **Sample Rate**: Fixed to 22050 Hz; higher sample rates available via config
5. **Language Support**: STT defaults to English; multilingual support via `language` parameter (may require different engines)

## K. Next Steps for Production

1. **Performance**: Consider caching TTS for frequently requested texts
2. **Backends**: Evaluate cloud providers (Google Cloud Speech-to-Text, AWS Polly) for higher accuracy/quality
3. **Accessibility**: Add ARIA labels and keyboard controls to voice widget
4. **Analytics**: Track STT/TTS usage and accuracy metrics
5. **Error Recovery**: Implement retry logic with exponential backoff for provider failures
6. **Monitoring**: Set up alerts for voice provider failures

