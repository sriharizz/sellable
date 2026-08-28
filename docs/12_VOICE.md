# 12. OPTIONAL VOICE INTEGRATION ARCHITECTURE: SELLABLE

## 1. Design Rule: Voice as a Thin, Non-Blocking Interface
Voice in SELLABLE is strictly an input/output transport adapter over the standard structured intent and decision APIs.
- Voice services contain **zero business logic**.
- The core commerce, decision engine, and Razorpay flows operate with 100% functionality even when voice is completely disabled.

---

## 2. Audio Pipeline

```
[ Microphone Audio ] 
        │
        ▼
 [ STT Provider ]  --> (faster-whisper / Web Speech API)
        │
        ▼
 [ Transcript Text ]
        │
        ▼
 [ POST /api/v1/intent ] --> (Standard SELLABLE Intent & Decision Engine)
        │
        ▼
 [ Decision Text & Explanation ]
        │
        ▼
 [ TTS Provider ]  --> (Piper / Kokoro / Web Speech Synthesis)
        │
        ▼
 [ Audio Playback ]
```

---

## 3. Fallback & Configuration
- **Browser-Native Web Speech API**: Default zero-installation client voice mode.
- **Local STT / TTS**: `faster-whisper` + `Piper` configured via `.env` (`VOICE_ENABLED=true`).
- **Silent Degradation**: If microphone permissions are denied or local models are missing, the UI seamlessly remains in text mode with no error banners.
