# 16. ENVIRONMENT VARIABLE DICTIONARY: SELLABLE

This document specifies every environment variable used in SELLABLE, its purpose, default value, and where to obtain credentials.

---

## 1. Core Application Variables

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `APP_ENV` | String | `development` | Environment mode (`development`, `test`, `production`). |
| `APP_NAME` | String | `SELLABLE` | Service name identifier. |
| `DEBUG` | Boolean | `true` | Enables FastAPI auto-reload and verbose logging. |
| `LOG_LEVEL` | String | `INFO` | Logging verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`). |
| `SECRET_KEY` | String | *(dev key)* | Secret key for session encryption and signing. |
| `API_V1_PREFIX` | String | `/api/v1` | Root URL prefix for REST endpoints. |
| `CORS_ORIGINS` | JSON List | `["http://localhost:5173"]` | Allowed CORS origins for web client. |

---

## 2. Database Variables

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `DATABASE_URL` | String | `sqlite+aiosqlite:///./data/sellable.db` | Async SQLAlchemy database connection URL. |
| `DATABASE_SYNC_URL`| String | `sqlite:///./data/sellable.db` | Sync connection URL for migrations and scripts. |

---

## 3. System & Payment Variables

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `SYSTEM_MODE` | String | `DEMO` | `DEMO` (deterministic mocks), `TEST` (live Razorpay Test Mode), or `BENCHMARK`. |
| `RAZORPAY_KEY_ID` | String | `rzp_test_placeholder` | Razorpay Key ID obtained from Razorpay Dashboard $\rightarrow$ Settings $\rightarrow$ API Keys. |
| `RAZORPAY_KEY_SECRET`| String | `placeholder_secret` | Razorpay Key Secret. |
| `RAZORPAY_WEBHOOK_SECRET`| String | `placeholder_secret` | Webhook signing secret configured in Razorpay dashboard. |
| `RAZORPAY_BASE_URL` | String | `https://api.razorpay.com/v1` | Official Razorpay API base URL. |

---

## 4. AI Provider Variables

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `LLM_PROVIDER` | String | `mock` | Active provider: `mock`, `openai`, `gemini`, `groq`. |
| `LLM_MODEL` | String | `gemini-2.5-flash` | Target model identifier. |
| `LLM_API_KEY` | String | `mock-api-key` | Generic API key if using single provider. |
| `OPENAI_API_KEY` | String | `""` | OpenAI API key from platform.openai.com. |
| `GEMINI_API_KEY` | String | `""` | Google AI Studio API key. |
| `GROQ_API_KEY` | String | `""` | GroqCloud API key for low-latency inference. |
| `LLM_TEMPERATURE` | Float | `0.1` | Sampling temperature for intent parsing. |

---

## 5. Optional Voice & Vision Variables

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `VOICE_ENABLED` | Boolean | `false` | Enables local voice STT/TTS pipelines. |
| `STT_PROVIDER` | String | `faster-whisper` | Speech-to-text engine. |
| `TTS_PROVIDER` | String | `piper` | Text-to-speech engine. |
| `VISION_ENABLED` | Boolean | `false` | Enables optional visual intervention service. |
