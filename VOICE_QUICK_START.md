# Quick Start: Voice Feature Testing

## TL;DR - Get Voice Working in 5 Minutes

### 1. Install Dependencies
```bash
pip install speechrecognition pocketsphinx pyttsx3
```

### 2. Ensure .env Has These
```bash
AI_PROVIDER=google
AI_LLM_API_KEY=<your-gemini-key>
AI_STT_PROVIDER=local
AI_TTS_PROVIDER=local
```

### 3. Start All Services
```bash
# Terminal 1
cd apps/ai-service && python -m uvicorn app.main:app --reload --port 8000

# Terminal 2
cd apps/api && go run ./cmd/api/main.go

# Terminal 3
cd apps/web && npm run dev
```

### 4. Open Chat
Navigate to `http://localhost:3000/chat`

### 5. Find Voice Widget
Scroll down in the message composer area. You'll see "Voice Testing" panel with:
- **STT Section**: Start Recording button
- **TTS Section**: Text input + Synthesize & Play button

### 6. Test STT
- Click "Start Recording"
- Say something: "What is pneumonia?"
- Click "Stop Recording"
- **You should see your transcript appear below in 2-3 seconds**

### 7. Test TTS
- Type text: "Pneumonia is a respiratory infection"
- Click "Synthesize & Play"
- **You should hear audio play from your speakers**

---

## What's New

### Files Added
- `apps/api/internal/httpserver/handlers/voice.go` — Voice HTTP endpoints
- `apps/api/internal/service/voice_service.go` — Voice service
- `apps/web/src/components/voice-widget.tsx` — Complete voice UI widget
- `VOICE_TESTING.md` — Full testing guide
- `VOICE_IMPLEMENTATION_SUMMARY.md` — Complete technical summary

### Files Modified
- `apps/api/internal/httpserver/server.go` — Registered voice routes
- `apps/api/cmd/api/main.go` — Wire up voice service
- `apps/api/internal/clients/ai_service.go` — Added audio fields
- `apps/web/src/lib/workspace-api.ts` — Added voice API functions
- `apps/web/src/app/chat/page.tsx` — Added voice widget to chat

---

## How to Verify

### Direct API Test (STT)
```bash
# Get your JWT token first, then:
curl -X POST http://localhost:8080/v1/voice/stt \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "audio_base64": "UklGRiY...",
    "mime_type": "audio/wav"
  }'
```

Expected: `{"transcript": "...", "provider": "local-stt", "mode": "operational"}`

### Direct API Test (TTS)
```bash
curl -X POST http://localhost:8080/v1/voice/tts \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello world"
  }'
```

Expected: `{"audio_base64": "UklGRiY...", "provider": "local-tts", "mode": "operational"}`

---

## Architecture at a Glance

```
Your Microphone
    ↓
Browser Recording (VoiceWidget)
    ↓
POST /v1/voice/stt (Go backend)
    ↓
POST /ai/v1/voice/stt (FastAPI)
    ↓
pocketsphinx (local speech recognition)
    ↓
Transcript returned to UI
```

and

```
Your Text
    ↓
POST /v1/voice/tts (Go backend)
    ↓
POST /ai/v1/voice/tts (FastAPI)
    ↓
pyttsx3 (local audio synthesis)
    ↓
Audio base64 returned
    ↓
Plays in browser
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Browser won't let me record audio" | Click "Allow" when microphone permission prompt appears. On localhost, you may need to enable insecure origins in Chrome. |
| "ModuleNotFoundError: speechrecognition" | Run `pip install speechrecognition pocketsphinx` |
| "No audio output" | Check system volume is on. Check browser speaker settings. Try refreshing page. |
| "Empty transcript" | Speak louder and clearer. pocketsphinx works best with clear, formal English. |
| "Provider error in response" | Check FastAPI terminal for Python errors. Verify pocketsphinx/pyttsx3 installed. |

---

## Files & Their Purpose

| File | Purpose |
|------|---------|
| `VOICE_IMPLEMENTATION_SUMMARY.md` | Complete technical overview (read for full details) |
| `VOICE_TESTING.md` | Detailed testing guide with examples (read for testing procedures) |
| `apps/api/internal/httpserver/handlers/voice.go` | Go HTTP handlers for STT/TTS |
| `apps/web/src/components/voice-widget.tsx` | React component with voice UI |
| `apps/web/src/lib/workspace-api.ts` | API wrapper functions |

---

## Expected Behavior

✅ **Correct behavior (what you should see):**
- STT: Microphone records → transcript appears → mode = "operational", provider = "local-stt"
- TTS: Text entered → audio plays → mode = "operational", provider = "local-tts"
- No errors in browser console
- No errors in terminal output
- Can use transcribed text in chat messages
- Can read agent responses aloud

❌ **Wrong behavior (what to fix):**
- Mock transcripts ("Mock transcription") = providers not installed
- "Mode: placeholder" = fallback mode active (providers missing)
- Silent audio = system volume or browser settings
- Provider errors = check terminal logs

---

## Key Env Variables

```bash
# These are already set in .env for voice
AI_STT_PROVIDER=local          # Use local pocketsphinx
AI_TTS_PROVIDER=local          # Use local pyttsx3

# LLM for chat responses
AI_PROVIDER=google             # Use Google Gemini
AI_LLM_API_KEY=...             # Your Gemini API key
```

No other configuration needed. Voice is ready to test with these defaults.

---

## Next: Optional Customization

Once you've verified STT/TTS work, you can:

1. **Switch to cloud providers**: Update `AI_STT_PROVIDER` and `AI_TTS_PROVIDER` in .env
2. **Change default voice**: Modify `AI_TTS_DEFAULT_VOICE` in .env
3. **Adjust sample rate**: Edit voice-widget.tsx (currently 22050 Hz)
4. **Add language support**: Pass `language` param to STT (e.g., "es" for Spanish)

But for now, **local providers are fully functional and ready to test.**

---

## Success Indicators

You'll know it's working when:

1. ✅ Voice Testing panel appears in chat (scroll down)
2. ✅ Start Recording button works (shows "Stop Recording" after click)
3. ✅ Transcript appears within 3 seconds after you speak
4. ✅ Transcript matches what you said (mostly — pocketsphinx ~85% accurate)
5. ✅ TTS produces playable audio
6. ✅ Both responses show `"mode": "operational"` (not placeholder)
7. ✅ Both show `"provider": "local-stt"` or `"local-tts"` (not mock)
8. ✅ No errors in browser console or terminal

---

**Voice is ready. Test it now!**

