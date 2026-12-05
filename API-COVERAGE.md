# API coverage

Every operation a secret key (`vm_sk_...`) can call, by app, and the SDK
method that wraps it. The list is the public API reference
(`GET /api/v1/developer/openapi.json`): operations that resolve the
current user and are not admin-only or on the key deny-list (`/admin`,
`/applications`, `/users`, `/auth`, `/debug`, `/subscriptions`, `/csrf`;
`/credits` is read-only). Permissions: `agents.*` for `/agents`,
`meet.*` for `/meet`, `media.*` for everything else.

Generated from the VoiceMint backend at `61b2628cfa5d`.

**Skipped** does not mean unreachable: every operation below can be called with `client.request(...)`,
which adds auth, retries and error mapping. It means there is no typed method for it
(yet), for the reason given.

## Summary

| App | Key-callable operations | Wrapped | Skipped |
|---|---:|---:|---:|
| Voice Lab | 341 | 36 | 305 |
| Voice Lab: studio apps | 191 | 0 | 191 |
| Music | 115 | 10 | 105 |
| Video | 11 | 5 | 6 |
| Image | 4 | 3 | 1 |
| Video & Image (shared) | 153 | 12 | 141 |
| Meet | 26 | 20 | 6 |
| Agents | 216 | 57 | 159 |
| Account | 15 | 1 | 14 |
| **Total** | **1072** | **144** | **928** |

WebSocket endpoints are not in the OpenAPI document:

| App | Socket | Status |
|---|---|---|
| Agents | `wss://.../api/v1/agents/{agent_id}/live` | skipped: live voice; open from a browser/app with a token from live_sessions.create |
| Meet | `wss://.../api/v1/meet/meets/{meet_id}/live` | skipped: live voice; open with a token from meet.meets.create_live_session |

Helpers that are not one endpoint: `jobs.wait`, `translation.wait_job`, `audio.wait_job`, `music.songs.wait`, `calls.wait` (polling); `jobs.download` (result files; the key is only sent to the API host).

## Voice Lab

| Endpoint | SDK method | Status |
|---|---|---|
| `POST /advanced-voice/clone/advanced` | - | skipped: not wrapped yet (use client.request) |
| `GET /advanced-voice/emotion-profiles` | - | skipped: not wrapped yet (use client.request) |
| `POST /advanced-voice/enhance` | - | skipped: not wrapped yet (use client.request) |
| `GET /advanced-voice/personality-presets` | - | skipped: not wrapped yet (use client.request) |
| `GET /advanced-voice/quality-metrics` | - | skipped: not wrapped yet (use client.request) |
| `POST /advanced-voice/style-transfer` | - | skipped: not wrapped yet (use client.request) |
| `POST /advanced-voice/synthesize` | - | skipped: not wrapped yet (use client.request) |
| `POST /ai-speech-classifier/analyze-content` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /ai-speech-classifier/classifier-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /ai-speech-classifier/classifier-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /ai-speech-classifier/classifier-history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /ai-speech-classifier/classifier-history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /ai-speech-classifier/classifier-history/{entry_id}/audio` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /ai-speech-classifier/classify` | - | skipped: not wrapped yet (use client.request) |
| `POST /ai-speech-classifier/detect-language` | - | skipped: not wrapped yet (use client.request) |
| `POST /ai-speech-classifier/export/pdf` | - | skipped: not wrapped yet (use client.request) |
| `GET /ai-speech-classifier/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /ai-speech-classifier/save-classifier-to-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /ai-speech-classifier/supported-languages` | - | skipped: not wrapped yet (use client.request) |
| `POST /ai-speech-classifier/transcribe` | - | skipped: not wrapped yet (use client.request) |
| `GET /audio-files/audio/{synthesis_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /audio-processing/convert` | `audio.convert` | covered |
| `GET /audio-processing/formats` | `audio.formats` | covered |
| `GET /audio-processing/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /audio-processing/history/by-preset/{preset}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /audio-processing/history/search` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /audio-processing/history/stats` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /audio-processing/history/{record_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /audio-processing/history/{record_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `PUT /audio-processing/history/{record_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /audio-processing/history/{record_id}/download` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /audio-processing/info` | `audio.info` | covered |
| `POST /audio-processing/isolate` | `audio.isolate` | covered |
| `GET /audio-processing/isolation-presets` | `audio.isolation_presets` | covered |
| `DELETE /audio-processing/jobs/{job_id}` | `audio.cancel_job` | covered |
| `GET /audio-processing/jobs/{job_id}` | `audio.get_job` | covered |
| `GET /audio-processing/jobs/{job_id}/tracks/{track_id}` | `audio.download_track` | covered |
| `POST /audio-processing/process` | `audio.process` | covered |
| `GET /audio/native/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /audio/native/history/by-conversion` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /audio/native/history/by-operation/{operation_type}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /audio/native/history/search` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /audio/native/history/stats` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /audio/native/history/{record_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /audio/native/history/{record_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `PUT /audio/native/history/{record_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /audio/native/history/{record_id}/download` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /audio/native/operations` | - | skipped: not wrapped yet (use client.request) |
| `POST /audio/native/process` | - | skipped: not wrapped yet (use client.request) |
| `GET /characters/` | - | skipped: not wrapped yet (use client.request) |
| `POST /characters/` | - | skipped: not wrapped yet (use client.request) |
| `POST /characters/from-template` | - | skipped: not wrapped yet (use client.request) |
| `GET /characters/popular` | - | skipped: not wrapped yet (use client.request) |
| `GET /characters/preview/{character_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /characters/regenerate-preview/{character_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /characters/search` | - | skipped: not wrapped yet (use client.request) |
| `POST /characters/synthesize` | - | skipped: not wrapped yet (use client.request) |
| `GET /characters/templates` | - | skipped: not wrapped yet (use client.request) |
| `GET /characters/voice-preview/{voice_id}` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /characters/{character_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /characters/{character_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /characters/{character_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /characters/{character_id}/personality` | - | skipped: not wrapped yet (use client.request) |
| `POST /characters/{character_id}/relationships` | - | skipped: not wrapped yet (use client.request) |
| `PUT /characters/{character_id}/speech-patterns` | - | skipped: not wrapped yet (use client.request) |
| `PUT /characters/{character_id}/voice-config` | - | skipped: not wrapped yet (use client.request) |
| `POST /chat/chat` | - | skipped: not wrapped yet (use client.request) |
| `POST /dubbing/dub` | `translation.dub` | covered |
| `GET /dubbing/status/{task_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /files/audio/{synthesis_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /files/character_speech/{filename}` | - | skipped: not wrapped yet (use client.request) |
| `GET /files/voice_samples/{filename}` | - | skipped: not wrapped yet (use client.request) |
| `GET /gemini-tts/check-access` | - | skipped: not wrapped yet (use client.request) |
| `POST /gemini-tts/generate` | - | skipped: not wrapped yet (use client.request) |
| `POST /gemini-tts/generate-multi-speaker` | - | skipped: not wrapped yet (use client.request) |
| `POST /gemini-tts/generate-with-style` | - | skipped: not wrapped yet (use client.request) |
| `GET /gemini-tts/preview/{voice_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /gemini-tts/regenerate-preview/{voice_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /gemini-tts/usage` | - | skipped: not wrapped yet (use client.request) |
| `GET /gemini-tts/voice-profiles` | - | skipped: not wrapped yet (use client.request) |
| `POST /gemini-tts/voice-suggestions` | - | skipped: not wrapped yet (use client.request) |
| `GET /gemini-tts/voices` | - | skipped: not wrapped yet (use client.request) |
| `POST /language/detect` | - | skipped: not wrapped yet (use client.request) |
| `POST /language/grammar-check` | - | skipped: not wrapped yet (use client.request) |
| `GET /language/languages` | - | skipped: not wrapped yet (use client.request) |
| `POST /language/pronunciation` | - | skipped: not wrapped yet (use client.request) |
| `POST /language/speech-to-text` | - | skipped: not wrapped yet (use client.request) |
| `GET /soundboard/categories` | - | skipped: not wrapped yet (use client.request) |
| `GET /soundboard/effects` | - | skipped: not wrapped yet (use client.request) |
| `GET /soundboard/presets` | - | skipped: not wrapped yet (use client.request) |
| `POST /soundboard/presets` | - | skipped: not wrapped yet (use client.request) |
| `GET /soundboard/sounds` | - | skipped: not wrapped yet (use client.request) |
| `POST /soundboard/sounds/bulk` | - | skipped: not wrapped yet (use client.request) |
| `GET /soundboard/sounds/recommendations` | - | skipped: not wrapped yet (use client.request) |
| `GET /soundboard/sounds/search/semantic` | - | skipped: not wrapped yet (use client.request) |
| `POST /soundboard/sounds/upload` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /soundboard/sounds/{sound_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /soundboard/sounds/{sound_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /soundboard/sounds/{sound_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /soundboard/sounds/{sound_id}/analyze` | - | skipped: not wrapped yet (use client.request) |
| `POST /soundboard/sounds/{sound_id}/play` | - | skipped: not wrapped yet (use client.request) |
| `POST /soundboard/sounds/{sound_id}/process` | - | skipped: not wrapped yet (use client.request) |
| `GET /soundboard/stats` | - | skipped: not wrapped yet (use client.request) |
| `GET /speech-conversation/audio/{filename}` | - | skipped: not wrapped yet (use client.request) |
| `POST /speech-conversation/conversation` | - | skipped: not wrapped yet (use client.request) |
| `POST /speech-to-text/batch` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /speech-to-text/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /speech-to-text/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /speech-to-text/history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /speech-to-text/history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /speech-to-text/history/{entry_id}/audio` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /speech-to-text/languages` | - | skipped: not wrapped yet (use client.request) |
| `GET /speech-to-text/preview` | - | skipped: not wrapped yet (use client.request) |
| `GET /speech-to-text/providers` | - | skipped: not wrapped yet (use client.request) |
| `POST /speech-to-text/save-to-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /speech-to-text/transcribe` | `speech_to_text.transcribe` | covered |
| `POST /speech-to-text/validate` | - | skipped: not wrapped yet (use client.request) |
| `POST /text-to-speech/` | `text_to_speech.create` | covered |
| `POST /text-to-speech/advanced-tts` | - | skipped: not wrapped yet (use client.request) |
| `POST /text-to-speech/contextual-tts` | - | skipped: not wrapped yet (use client.request) |
| `POST /text-to-speech/convert-format` | - | skipped: not wrapped yet (use client.request) |
| `POST /text-to-speech/dynamic-tts` | - | skipped: not wrapped yet (use client.request) |
| `POST /text-to-speech/emotion-tts` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /text-to-speech/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /text-to-speech/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /text-to-speech/history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /text-to-speech/history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /text-to-speech/history/{entry_id}/audio` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /text-to-speech/multi-voice-tts` | - | skipped: not wrapped yet (use client.request) |
| `POST /text-to-speech/prosody-tts` | - | skipped: not wrapped yet (use client.request) |
| `POST /text-to-speech/save-to-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /text-to-speech/style-tts` | - | skipped: not wrapped yet (use client.request) |
| `POST /text-to-speech/voice-enhancement` | - | skipped: not wrapped yet (use client.request) |
| `POST /text-to-speech/voice-mixing` | - | skipped: not wrapped yet (use client.request) |
| `POST /text-to-speech/voice-style-transfer` | - | skipped: not wrapped yet (use client.request) |
| `GET /translation/audio/{audio_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /translation/batch` | - | skipped: not wrapped yet (use client.request) |
| `POST /translation/detect-language` | `translation.detect_language` | covered |
| `POST /translation/dub-video` | - | skipped: placeholder: answers 'under development' and never dubs (backend gap) |
| `GET /translation/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /translation/job/{job_id}` | `translation.delete_job` | covered |
| `GET /translation/job/{job_id}/result` | `translation.job_result` | covered |
| `GET /translation/job/{job_id}/status` | `translation.get_job` | covered |
| `GET /translation/jobs` | `translation.list_jobs` | covered |
| `GET /translation/languages` | `translation.languages` | covered |
| `POST /translation/save-translation-to-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /translation/translate-audio` | `translation.audio` | covered |
| `POST /translation/translate-audio-job` | `translation.create_audio_job` | covered |
| `POST /translation/translate-document` | - | skipped: not wrapped yet (use client.request) |
| `POST /translation/translate-text` | `translation.text` | covered |
| `DELETE /translation/translation-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /translation/translation-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /translation/translation-history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /translation/translation-history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /translation/translation-history/{entry_id}/audio` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /video-dubbing/projects` | `video.dubbing.list_projects` | covered |
| `POST /video-dubbing/projects` | `video.dubbing.create_project` | covered |
| `DELETE /video-dubbing/projects/{project_id}` | `video.dubbing.delete_project` | covered |
| `GET /video-dubbing/projects/{project_id}` | `video.dubbing.get_project` | covered |
| `GET /video-dubbing/projects/{project_id}/download/{target_language}` | `video.dubbing.download` | covered |
| `POST /video-dubbing/projects/{project_id}/dub` | `video.dubbing.dub` | covered |
| `POST /video-dubbing/projects/{project_id}/upload` | `video.dubbing.upload` | covered |
| `DELETE /voice-analysis/analysis-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-analysis/analysis-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /voice-analysis/analysis-history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-analysis/analysis-history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-analysis/analysis-history/{entry_id}/audio` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /voice-analysis/analyze` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-analysis/analyze-with-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /voice-analysis/export/csv` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-analysis/export/pdf` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-analysis/metrics` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-analysis/save-analysis-to-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /voice-analytics/analyze` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-analytics/benchmarks` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-analytics/compare` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-analytics/dashboard` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-analytics/emotion-analysis` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-analytics/health-analysis` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-analytics/metrics/available` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-analytics/quality-assessment` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-cloning/clone` | `voices.clone` | covered |
| `POST /voice-cloning/create-voice` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-cloning/generate` | `voices.speak` | covered |
| `DELETE /voice-cloning/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-cloning/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /voice-cloning/history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-cloning/history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-cloning/history/{entry_id}/audio` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-cloning/preview/{voice_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-cloning/profiles` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /voice-cloning/profiles/{voice_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-cloning/profiles/{voice_id}` | - | skipped: not wrapped yet (use client.request) |
| `PATCH /voice-cloning/profiles/{voice_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-cloning/save-to-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /voice-cloning/start-training/{voice_clone_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-cloning/training-status/{task_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-cloning/upload-sample` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /voice-cloning/voice/{voice_clone_id}` | `voices.delete` | covered |
| `GET /voice-cloning/voice/{voice_clone_id}` | `voices.get` | covered |
| `GET /voice-cloning/voices` | `voices.list` | covered |
| `POST /voice-effects/apply` | `audio.apply_effects` | covered |
| `GET /voice-effects/effects` | `audio.effects` | covered |
| `DELETE /voice-effects/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-effects/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /voice-effects/history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-effects/history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-effects/history/{entry_id}/audio` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /voice-effects/save-to-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-library/categories` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-library/featured` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-library/license-types` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-library/search` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-library/submit` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-library/trending` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-library/voice/{voice_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-library/voice/{voice_id}/download` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-library/voice/{voice_id}/review` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-library/voice/{voice_id}/stats` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-library/voice/{voice_id}/usage` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-processing/analysis-dashboard` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/analyze-health` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/analyze-quality` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/apply-effects` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/clone-with-style` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/compare-voices` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/conversation/action-items` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/conversation/context` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/conversation/emotion-analysis` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/conversation/feedback` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `GET /voice-processing/conversation/history/{conversation_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `POST /voice-processing/conversation/process` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/conversation/process/enhanced` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/conversation/sentiment` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/conversation/start` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/conversation/summarize` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/conversation/topics` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/conversation/transcribe` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/detect-activity` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/detect-characteristics` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `GET /voice-processing/effects` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/emotion-timeline` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/enhance-pipeline` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/process` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `GET /voice-processing/result/{task_id}` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `GET /voice-processing/status/{task_id}` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/synthesize-from-text` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/transfer-style` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/translate-multilingual` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/verify-identity` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice-analysis-dashboard` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice-batch` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice-biometrics` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice-comparison` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice-demographics` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice-effects` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice-integration` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice-optimization` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice-quality` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice-security` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice-stress` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/adapt` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/adapt/pipeline` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/augment` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/clone/advanced` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/compare/advanced` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/emotion/analyze` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/enhance` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/interpolate` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/mix` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/multi-speaker` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/process/batch` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/quality/assess` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/quality/enhance` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/restore` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style-transfer` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/adaptability-preserve` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/articulation-preserve` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/consistency-preserve` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/content-preserve` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/contextual` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/emotion-preserve` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/evolve` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/expressiveness-preserve` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/fuse` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/intelligibility-preserve` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/naturalness-preserve` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/prosody-preserve` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/recommend` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/robustness-preserve` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/style/timbre-preserve` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `GET /voice-processing/voice/styles` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/sync` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `POST /voice-processing/voice/synthesize` | - | skipped: experimental, used by no VoiceMint app; not wrapped (use client.request) |
| `GET /voice-profiles/` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-profiles/` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-profiles/catalog` | `voices.catalog` | covered |
| `GET /voice-profiles/catalog/providers` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-profiles/favorites/list` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-profiles/search` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /voice-profiles/{voice_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-profiles/{voice_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /voice-profiles/{voice_id}` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /voice-profiles/{voice_id}/favorite` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-profiles/{voice_id}/favorite` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-profiles/{voice_id}/provider-config` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /voice-streaming/session/{session_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-streaming/session/{session_id}/status` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-streaming/start-session` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-streaming/stream/configure` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-synthesis/emotions` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-synthesis/synthesize` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-synthesis/synthesize/advanced` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-synthesis/synthesize/batch` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-synthesis/voiceover/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-synthesis/voiceover/history/by-emotion/{emotion}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-synthesis/voiceover/history/by-project/{project_name}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-synthesis/voiceover/history/by-voice/{voice_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-synthesis/voiceover/history/search` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-synthesis/voiceover/history/stats` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /voice-synthesis/voiceover/history/{record_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-synthesis/voiceover/history/{record_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `PUT /voice-synthesis/voiceover/history/{record_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-synthesis/voiceover/history/{record_id}/download` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-synthesis/voices` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-synthesis/voices/{voice_id}/sample` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-training/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-training/history/{lesson_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voice-training/modules` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice-training/practice/analyze` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-training/progress` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice-training/reference-audio/{lesson_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /voice/voices` | - | skipped: not wrapped yet (use client.request) |
| `POST /voice/voices` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /voiceover-history/` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voiceover-history/` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voiceover-history/project/{project_name}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voiceover-history/voice/{voice_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /voiceover-history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voiceover-history/{entry_id}` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /voiceover-history/{entry_id}/audio` | - | skipped: web-app history screens; not wrapped (use client.request) |

## Voice Lab: studio apps

| Endpoint | SDK method | Status |
|---|---|---|
| `GET /accessibility/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /accessibility/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /accessibility/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /accessibility/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /accessibility/projects/{project_id}/add-image` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /accessibility/projects/{project_id}/add-text` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /accessibility/projects/{project_id}/generate` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /accessibility/projects/{project_id}/items/{item_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /ad-audio/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /ad-audio/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /ad-audio/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /ad-audio/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `PUT /ad-audio/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /ad-audio/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /ad-audio/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /ad-studio/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /ad-studio/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /ad-studio/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /ad-studio/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /ad-studio/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /ad-studio/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /ad-studio/projects/{project_id}/generate-variations` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /audio-branding/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /audio-branding/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /audio-branding/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /audio-branding/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /audio-branding/projects/{project_id}/generate` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /audiobook/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /audiobook/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /audiobook/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /audiobook/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /audiobook/projects/{project_id}/generate` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /audiobook/projects/{project_id}/parse-document` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /audiobook/projects/{project_id}/parse-text` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /blog-to-podcast/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /blog-to-podcast/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /blog-to-podcast/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /blog-to-podcast/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `PUT /blog-to-podcast/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /blog-to-podcast/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /blog-to-podcast/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /brand-voice/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /brand-voice/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /brand-voice/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /brand-voice/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /brand-voice/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /brand-voice/projects/{project_id}/generate-scripts` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /channel-branding/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /channel-branding/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /channel-branding/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /channel-branding/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /channel-branding/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /channel-branding/projects/{project_id}/generate-scripts` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /channel-branding/projects/{project_id}/regenerate-asset/{asset_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /course-narrator/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /course-narrator/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /course-narrator/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /course-narrator/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /course-narrator/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /course-narrator/projects/{project_id}/generate-narration` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /course-narrator/projects/{project_id}/parse-document` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /course-narrator/projects/{project_id}/parse-text` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /documentary/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /documentary/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /documentary/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /documentary/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /documentary/projects/{project_id}/audio-url` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /documentary/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /documentary/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /drama-studio/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /drama-studio/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /drama-studio/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /drama-studio/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /drama-studio/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /drama-studio/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /elearning/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /elearning/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /elearning/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /elearning/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /elearning/projects/{project_id}/generate` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /elearning/projects/{project_id}/parse-document` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /elearning/projects/{project_id}/parse-text` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /elearning/projects/{project_id}/structure` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /language-trainer/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /language-trainer/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /language-trainer/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /language-trainer/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /language-trainer/projects/{project_id}/evaluate-pronunciation` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /language-trainer/projects/{project_id}/evaluate-pronunciation-upload` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /language-trainer/projects/{project_id}/generate-phrases` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /language-trainer/projects/{project_id}/generate-reference-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /lecture-summarizer/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /lecture-summarizer/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /lecture-summarizer/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /lecture-summarizer/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /lecture-summarizer/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /lecture-summarizer/projects/{project_id}/generate-summary` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /lecture-summarizer/projects/{project_id}/parse-document` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /lecture-summarizer/projects/{project_id}/source-text` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /meditation/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /meditation/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /meditation/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /meditation/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /meditation/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /meditation/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /news-bulletin/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /news-bulletin/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /news-bulletin/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /news-bulletin/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /news-bulletin/projects/{project_id}/add-story` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /news-bulletin/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /news-bulletin/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /podcast/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /podcast/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /podcast/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /podcast/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /podcast/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /podcast/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /product-localizer/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /product-localizer/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /product-localizer/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /product-localizer/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `PUT /product-localizer/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /product-localizer/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /product-localizer/projects/{project_id}/translate` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /product-voiceover/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /product-voiceover/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /product-voiceover/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /product-voiceover/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /product-voiceover/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /product-voiceover/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /quiz-audio/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /quiz-audio/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /quiz-audio/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /quiz-audio/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `PUT /quiz-audio/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /quiz-audio/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /quiz-audio/projects/{project_id}/generate-questions` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /radio-show/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /radio-show/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /radio-show/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /radio-show/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /radio-show/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /radio-show/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /sfx-generator/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /sfx-generator/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /sfx-generator/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /sfx-generator/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /sfx-generator/projects/{project_id}/effects/{effect_id}/regenerate` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /sfx-generator/projects/{project_id}/generate-effect` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /social-audio/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /social-audio/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /social-audio/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /social-audio/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /social-audio/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /social-audio/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /sports-commentary/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /sports-commentary/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /sports-commentary/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /sports-commentary/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /sports-commentary/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /sports-commentary/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /trailer-voice/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /trailer-voice/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /trailer-voice/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /trailer-voice/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /trailer-voice/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /trailer-voice/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `PUT /trailer-voice/projects/{project_id}/script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /voice-acting/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /voice-acting/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /voice-acting/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /voice-acting/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /voice-acting/projects/{project_id}/add-line` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /voice-acting/projects/{project_id}/generate-all` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /voice-acting/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /voice-acting/projects/{project_id}/lines/{line_id}/generate-take` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /voiceover-gen/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /voiceover-gen/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /voiceover-gen/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /voiceover-gen/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /voiceover-gen/projects/{project_id}/generate` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /voiceover-gen/projects/{project_id}/parse-document` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /voiceover-gen/projects/{project_id}/parse-text` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /youtube-voiceover/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /youtube-voiceover/projects` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `DELETE /youtube-voiceover/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `GET /youtube-voiceover/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `PUT /youtube-voiceover/projects/{project_id}` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /youtube-voiceover/projects/{project_id}/generate-audio` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |
| `POST /youtube-voiceover/projects/{project_id}/generate-script` | - | skipped: studio app project workflow (web-app UI); not wrapped (use client.request) |

## Music

| Endpoint | SDK method | Status |
|---|---|---|
| `POST /music-generation/generate` | `music.generate` | covered |
| `POST /music-generation/generate-async` | - | skipped: fake job: no generation is started (backend gap) |
| `POST /music-generation/generate-enhanced` | - | skipped: not wrapped yet (use client.request) |
| `POST /music-generation/generate-openai` | - | skipped: not wrapped yet (use client.request) |
| `GET /music-generation/jobs/{job_id}` | - | skipped: always answers 'completed' with a made-up track (backend gap) |
| `DELETE /music-generation/music-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /music-generation/music-history` | `music.history` | covered |
| `DELETE /music-generation/music-history/{entry_id}` | `music.delete_history_entry` | covered |
| `GET /music-generation/music-history/{entry_id}` | `music.get_history_entry` | covered |
| `GET /music-generation/music-history/{entry_id}/audio` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /music-generation/samples/{style}` | - | skipped: not wrapped yet (use client.request) |
| `POST /music-generation/save-music-to-history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /music-generation/styles/{style}` | - | skipped: not wrapped yet (use client.request) |
| `GET /music-generation/track/{track_id}` | - | skipped: process-local store, no ownership check (backend gap) |
| `GET /music-generation/tracks` | - | skipped: process-local list, not per account (backend gap); use music.history |
| `DELETE /music-generation/tracks/{track_id}` | - | skipped: process-local store, no ownership check (backend gap) |
| `POST /music-generation/tracks/{track_id}/extend` | - | skipped: process-local store, no ownership check (backend gap) |
| `POST /music-generation/tracks/{track_id}/remix` | - | skipped: process-local store, no ownership check (backend gap) |
| `GET /music/albums` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/albums` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /music/albums/{album_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/albums/{album_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/albums/{album_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/albums/{album_id}/audit` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/albums/{album_id}/bundle` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/albums/{album_id}/cover` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/albums/{album_id}/cover/generate` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/albums/{album_id}/tracks` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/albums/{album_id}/tracks/order` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /music/albums/{album_id}/tracks/{song_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/analytics/creator-stats` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/analytics/track` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/artist-profile` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/artist-profile` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/assistant/conversations` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/assistant/conversations` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/assistant/conversations/send` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /music/assistant/conversations/{conversation_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/assistant/conversations/{conversation_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/assistant/messages` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/assistant/messages` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/explore/{song_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/explore/{song_id}/like` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/explore/{song_id}/play` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/explore/{song_id}/report` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /music/likes` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/lyria3/generate` | `music.generate_lyria` | covered |
| `GET /music/lyria3/info` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/notifications` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/notifications/mark-all-read` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/notifications/unread-count` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/personas` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/personas` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /music/personas/{persona_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/playlists` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/playlists` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /music/playlists/{playlist_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/playlists/{playlist_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/playlists/{playlist_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/playlists/{playlist_id}/songs` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /music/playlists/{playlist_id}/songs/{song_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/release/{song_id}/cover` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/release/{song_id}/cover/generate` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/release/{song_id}/metadata` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/release/{song_id}/metadata` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/release/{song_id}/versions/{version_id}/audit` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/release/{song_id}/versions/{version_id}/bundle` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/release/{song_id}/versions/{version_id}/clip` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/release/{song_id}/versions/{version_id}/export` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/release/{song_id}/versions/{version_id}/master` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/release/{song_id}/versions/{version_id}/trim` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/research/analyze` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/research/auto-tags` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/research/collections` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/research/collections` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/research/collections/{collection_id}/items` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/research/collections/{collection_id}/items` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/research/collections/{collection_id}/items/{item_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/research/production-read` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/research/raga-explain` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/research/semantic-search` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/research/stem-coach` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/songs` | `music.songs.list` | covered |
| `POST /music/songs` | `music.songs.create` | covered |
| `DELETE /music/songs/{song_id}` | `music.songs.delete` | covered |
| `GET /music/songs/{song_id}` | `music.songs.get` | covered |
| `PUT /music/songs/{song_id}/audio` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/songs/{song_id}/cover/generate` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/songs/{song_id}/export-project` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/songs/{song_id}/favorite` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/songs/{song_id}/jobs/{job_id}` | `music.songs.job` | covered |
| `POST /music/songs/{song_id}/publish` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/songs/{song_id}/stem-mix` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/songs/{song_id}/stems` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/songs/{song_id}/stems/{job_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/studio/{song_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/studio/{song_id}/alternates` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/studio/{song_id}/draft` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/studio/{song_id}/extend-lyrics` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/studio/{song_id}/generate-audio` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/studio/{song_id}/music-prompt` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/studio/{song_id}/regenerate-section` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/studio/{song_id}/rewrite-lyrics` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/studio/{song_id}/section-lock` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /music/studio/{song_id}/versions/{version_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/studio/{song_id}/versions/{version_id}/activate` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/studio/{song_id}/versions/{version_id}/jobs/{job_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /music/studio/{song_id}/versions/{version_id}/label` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/studio/{song_id}/versions/{version_id}/restore` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/templates` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/templates/catalog/{template_id}/use` | - | skipped: not wrapped yet (use client.request) |
| `GET /music/templates/today` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/templates/{template_id}/attach-song` | - | skipped: not wrapped yet (use client.request) |
| `POST /music/templates/{template_id}/use` | - | skipped: not wrapped yet (use client.request) |

## Video

| Endpoint | SDK method | Status |
|---|---|---|
| `GET /ai-models/video` | `video.models` | covered |
| `POST /generate/batch/video` | - | skipped: not wrapped yet (use client.request) |
| `GET /generate/extended/` | `jobs.get` | covered |
| `GET /generate/extended/estimate/credits` | - | skipped: not wrapped yet (use client.request) |
| `GET /generate/extended/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /generate/extended/stats` | - | skipped: not wrapped yet (use client.request) |
| `POST /generate/extended/video` | `video.create_extended` | covered |
| `GET /generate/extended/{workflow_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /generate/extended/{workflow_id}/cancel` | - | skipped: not wrapped yet (use client.request) |
| `GET /generate/extended/{workflow_id}/status` | `video.extended_status` | covered |
| `POST /generate/video` | `video.generate` | covered |

## Image

| Endpoint | SDK method | Status |
|---|---|---|
| `GET /ai-models/image` | `image.models` | covered |
| `POST /generate/batch/image` | - | skipped: not wrapped yet (use client.request) |
| `POST /generate/image` | `image.generate` | covered |
| `POST /generate/image-tool` | `image.edit` | covered |

## Video & Image (shared)

| Endpoint | SDK method | Status |
|---|---|---|
| `GET /agent/catalog` | - | skipped: not wrapped yet (use client.request) |
| `POST /agent/chat` | - | skipped: not wrapped yet (use client.request) |
| `POST /agent/chat/stream` | - | skipped: not wrapped yet (use client.request) |
| `POST /agent/plan/edit` | - | skipped: not wrapped yet (use client.request) |
| `POST /agent/rerun` | - | skipped: not wrapped yet (use client.request) |
| `POST /agent/run` | - | skipped: not wrapped yet (use client.request) |
| `GET /agent/sessions` | - | skipped: not wrapped yet (use client.request) |
| `GET /agent/sessions/{session_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /ai-models` | - | skipped: not wrapped yet (use client.request) |
| `GET /ai-models/by-type` | - | skipped: not wrapped yet (use client.request) |
| `GET /ai-models/featured` | - | skipped: not wrapped yet (use client.request) |
| `GET /ai-models/new` | - | skipped: not wrapped yet (use client.request) |
| `GET /ai-models/popular` | - | skipped: not wrapped yet (use client.request) |
| `GET /ai-models/{model_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /ai-models/{model_id}/capabilities` | - | skipped: not wrapped yet (use client.request) |
| `POST /ai-models/{model_id}/estimate` | - | skipped: not wrapped yet (use client.request) |
| `POST /ai-models/{model_id}/use` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets` | - | skipped: not wrapped yet (use client.request) |
| `POST /assets/bulk-use` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets/popular` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets/recent` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets/system/backgrounds` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets/system/browse` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets/system/categories` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets/system/fonts` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets/system/music` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets/system/overlays` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets/system/sound-effects` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets/system/stickers` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets/system/transitions` | - | skipped: not wrapped yet (use client.request) |
| `POST /assets/upload` | `image.upload` | covered |
| `DELETE /assets/{asset_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /assets/{asset_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /assets/{asset_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /assets/{asset_id}/use` | - | skipped: not wrapped yet (use client.request) |
| `GET /brand-kits` | - | skipped: not wrapped yet (use client.request) |
| `POST /brand-kits` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /brand-kits/{brand_kit_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /brand-kits/{brand_kit_id}` | - | skipped: not wrapped yet (use client.request) |
| `PATCH /brand-kits/{brand_kit_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /brand-kits/{brand_kit_id}/set-default` | - | skipped: not wrapped yet (use client.request) |
| `POST /brand-kits/{brand_kit_id}/upload-asset` | - | skipped: not wrapped yet (use client.request) |
| `GET /collections` | - | skipped: not wrapped yet (use client.request) |
| `POST /collections` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /collections/{collection_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /collections/{collection_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /collections/{collection_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /collections/{collection_id}/generations` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /collections/{collection_id}/generations/{generation_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /compositions` | - | skipped: not wrapped yet (use client.request) |
| `POST /compositions/render` | - | skipped: not wrapped yet (use client.request) |
| `POST /compositions/storyboard` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /compositions/{composition_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /compositions/{composition_id}` | - | skipped: not wrapped yet (use client.request) |
| `PATCH /compositions/{composition_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /compositions/{composition_id}/cancel` | - | skipped: not wrapped yet (use client.request) |
| `PATCH /compositions/{composition_id}/captions` | - | skipped: not wrapped yet (use client.request) |
| `POST /compositions/{composition_id}/captions/transcribe` | - | skipped: not wrapped yet (use client.request) |
| `POST /compositions/{composition_id}/duplicate` | - | skipped: not wrapped yet (use client.request) |
| `POST /compositions/{composition_id}/storyboard/regenerate` | - | skipped: not wrapped yet (use client.request) |
| `GET /explore` | - | skipped: not wrapped yet (use client.request) |
| `GET /explore/{generation_id}/comments` | - | skipped: not wrapped yet (use client.request) |
| `POST /explore/{generation_id}/comments` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /explore/{generation_id}/comments/{comment_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /explore/{generation_id}/like` | - | skipped: not wrapped yet (use client.request) |
| `POST /explore/{generation_id}/report` | - | skipped: not wrapped yet (use client.request) |
| `GET /generate/` | `jobs.list` | covered |
| `GET /generate/analytics` | `jobs.get` | covered |
| `GET /generate/batch/` | `jobs.get` | covered |
| `GET /generate/batch/stats` | - | skipped: not wrapped yet (use client.request) |
| `GET /generate/batch/{batch_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /generate/batch/{batch_id}/cancel` | - | skipped: not wrapped yet (use client.request) |
| `GET /generate/batch/{batch_id}/generations` | - | skipped: not wrapped yet (use client.request) |
| `PATCH /generate/batch/{batch_id}/priority` | - | skipped: not wrapped yet (use client.request) |
| `POST /generate/bulk-download` | - | skipped: not wrapped yet (use client.request) |
| `POST /generate/enhance-prompt` | - | skipped: not wrapped yet (use client.request) |
| `GET /generate/favorites` | `jobs.get` | covered |
| `GET /generate/history` | `jobs.get` | covered |
| `GET /generate/stats` | `jobs.get` | covered |
| `DELETE /generate/{generation_id}` | `jobs.delete` | covered |
| `GET /generate/{generation_id}` | `jobs.get` | covered |
| `POST /generate/{generation_id}/add-sound` | - | skipped: not wrapped yet (use client.request) |
| `POST /generate/{generation_id}/cancel` | `jobs.cancel` | covered |
| `POST /generate/{generation_id}/describe` | - | skipped: not wrapped yet (use client.request) |
| `PUT /generate/{generation_id}/favorite` | - | skipped: not wrapped yet (use client.request) |
| `POST /generate/{generation_id}/publish` | - | skipped: not wrapped yet (use client.request) |
| `POST /generate/{generation_id}/retry` | `jobs.retry` | covered |
| `POST /generate/{generation_id}/share` | - | skipped: not wrapped yet (use client.request) |
| `GET /generate/{generation_id}/status` | `jobs.status` | covered |
| `PUT /generate/{generation_id}/tags` | - | skipped: not wrapped yet (use client.request) |
| `GET /pro-studio` | - | skipped: not wrapped yet (use client.request) |
| `GET /pro-studio/executions` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /pro-studio/executions/{execution_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /pro-studio/executions/{execution_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /pro-studio/{slug}` | - | skipped: not wrapped yet (use client.request) |
| `POST /pro-studio/{slug}/estimate-credits` | - | skipped: not wrapped yet (use client.request) |
| `POST /pro-studio/{slug}/generate-image` | - | skipped: not wrapped yet (use client.request) |
| `POST /pro-studio/{slug}/run` | - | skipped: not wrapped yet (use client.request) |
| `GET /projects` | - | skipped: not wrapped yet (use client.request) |
| `POST /projects` | - | skipped: not wrapped yet (use client.request) |
| `GET /projects/recent` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /projects/{project_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /projects/{project_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /projects/{project_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /projects/{project_id}/set-default` | - | skipped: not wrapped yet (use client.request) |
| `GET /projects/{project_id}/status` | - | skipped: not wrapped yet (use client.request) |
| `GET /publishing/connections` | - | skipped: not wrapped yet (use client.request) |
| `GET /publishing/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `DELETE /publishing/instagram/disconnect` | - | skipped: not wrapped yet (use client.request) |
| `GET /publishing/instagram/oauth/start` | - | skipped: not wrapped yet (use client.request) |
| `POST /publishing/instagram/publish` | - | skipped: not wrapped yet (use client.request) |
| `GET /publishing/instagram/status` | - | skipped: not wrapped yet (use client.request) |
| `GET /publishing/scheduled` | - | skipped: not wrapped yet (use client.request) |
| `POST /publishing/scheduled` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /publishing/scheduled/{scheduled_post_id}` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /publishing/tiktok/disconnect` | - | skipped: not wrapped yet (use client.request) |
| `GET /publishing/tiktok/oauth/start` | - | skipped: not wrapped yet (use client.request) |
| `POST /publishing/tiktok/publish` | - | skipped: not wrapped yet (use client.request) |
| `GET /publishing/tiktok/status` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /publishing/youtube/disconnect` | - | skipped: not wrapped yet (use client.request) |
| `GET /publishing/youtube/oauth/start` | - | skipped: not wrapped yet (use client.request) |
| `POST /publishing/youtube/publish` | - | skipped: not wrapped yet (use client.request) |
| `GET /publishing/youtube/status` | - | skipped: not wrapped yet (use client.request) |
| `GET /saved-prompts/` | - | skipped: not wrapped yet (use client.request) |
| `POST /saved-prompts/` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /saved-prompts/{prompt_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /saved-prompts/{prompt_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /saved-prompts/{prompt_id}/use` | - | skipped: not wrapped yet (use client.request) |
| `GET /shared/my/links` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /shared/{slug}` | - | skipped: not wrapped yet (use client.request) |
| `GET /storyboard-drafts` | - | skipped: not wrapped yet (use client.request) |
| `POST /storyboard-drafts` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /storyboard-drafts/{draft_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /storyboard-drafts/{draft_id}` | - | skipped: not wrapped yet (use client.request) |
| `PUT /storyboard-drafts/{draft_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /storyboard/preview` | - | skipped: not wrapped yet (use client.request) |
| `GET /studio-templates` | - | skipped: not wrapped yet (use client.request) |
| `GET /studio-templates/{slug}` | - | skipped: not wrapped yet (use client.request) |
| `GET /studio-templates/{slug}/preview` | - | skipped: not wrapped yet (use client.request) |
| `POST /studio-templates/{slug}/validate` | - | skipped: not wrapped yet (use client.request) |
| `GET /templates` | - | skipped: not wrapped yet (use client.request) |
| `GET /templates/categories` | - | skipped: not wrapped yet (use client.request) |
| `GET /templates/{template_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /templates/{template_id}/use` | - | skipped: not wrapped yet (use client.request) |
| `GET /use-cases/` | - | skipped: not wrapped yet (use client.request) |
| `GET /use-cases/categories` | - | skipped: not wrapped yet (use client.request) |
| `GET /use-cases/executions` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /use-cases/executions/{execution_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /use-cases/executions/{execution_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /use-cases/{slug}` | - | skipped: not wrapped yet (use client.request) |
| `POST /use-cases/{slug}/estimate-credits` | - | skipped: not wrapped yet (use client.request) |
| `POST /use-cases/{slug}/generate-image` | - | skipped: not wrapped yet (use client.request) |
| `POST /use-cases/{slug}/run` | - | skipped: not wrapped yet (use client.request) |

## Meet

| Endpoint | SDK method | Status |
|---|---|---|
| `GET /meet/categories` | `meet.categories` | covered |
| `POST /meet/categories` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /meet/categories/{category_id}` | - | skipped: not wrapped yet (use client.request) |
| `GET /meet/experts` | `meet.experts.list` | covered |
| `POST /meet/experts` | `meet.experts.create` | covered |
| `DELETE /meet/experts/{expert_id}` | `meet.experts.delete` | covered |
| `GET /meet/experts/{expert_id}` | `meet.experts.get` | covered |
| `PUT /meet/experts/{expert_id}` | `meet.experts.update` | covered |
| `GET /meet/experts/{expert_id}/sessions` | `meet.experts.sessions` | covered |
| `POST /meet/experts/{expert_id}/sessions` | `meet.experts.start_session` | covered |
| `GET /meet/experts/{expert_id}/suggest-characters` | - | skipped: not wrapped yet (use client.request) |
| `GET /meet/meets` | `meet.meets.list` | covered |
| `POST /meet/meets` | `meet.meets.create` | covered |
| `DELETE /meet/meets/{meet_id}` | `meet.meets.delete` | covered |
| `GET /meet/meets/{meet_id}` | `meet.meets.get` | covered |
| `PUT /meet/meets/{meet_id}` | `meet.meets.update` | covered |
| `GET /meet/meets/{meet_id}/claims` | `meet.meets.claims` | covered |
| `POST /meet/meets/{meet_id}/end` | `meet.meets.end` | covered |
| `POST /meet/meets/{meet_id}/live-sessions` | `meet.meets.create_live_session` | covered |
| `PUT /meet/meets/{meet_id}/questions` | `meet.meets.set_questions` | covered |
| `POST /meet/meets/{meet_id}/sources` | `meet.meets.add_source` | covered |
| `DELETE /meet/meets/{meet_id}/sources/{source_id}` | `meet.meets.remove_source` | covered |
| `PUT /meet/meets/{meet_id}/transcript` | - | skipped: not wrapped yet (use client.request) |
| `GET /meet/personas` | `meet.personas` | covered |
| `GET /meet/personas/facets` | - | skipped: not wrapped yet (use client.request) |
| `GET /meet/personas/featured` | - | skipped: not wrapped yet (use client.request) |

## Agents

| Endpoint | SDK method | Status |
|---|---|---|
| `GET /agents` | `agents.list` | covered |
| `POST /agents` | `agents.create` | covered |
| `GET /agents/analytics` | `agents.get` | covered |
| `GET /agents/bookings` | `agents.get` | covered |
| `POST /agents/bookings/{booking_id}/cancel` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/calendar/connections` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/calendar/connections` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/calendar/connections/{connection_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PATCH /agents/calendar/connections/{connection_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/calendar/connections/{connection_id}/calendars` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/calendar/connections/{connection_id}/test` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/calendar/oauth/{provider}/start` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/calendar/providers` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/callbacks` | `agents.get` | covered |
| `GET /agents/callbacks/settings` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PATCH /agents/callbacks/settings` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/callbacks/{callback_id}/cancel` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/calls` | `calls.list` | covered |
| `POST /agents/calls` | `calls.create` | covered |
| `GET /agents/calls/{call_id}` | `calls.get` | covered |
| `GET /agents/calls/{call_id}/debug` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/calls/{call_id}/recording` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/campaigns` | `campaigns.list` | covered |
| `POST /agents/campaigns` | `campaigns.create` | covered |
| `POST /agents/campaigns/json` | `campaigns.create_from_contacts` | covered |
| `POST /agents/campaigns/preview` | `campaigns.preview` | covered |
| `DELETE /agents/campaigns/{campaign_id}` | `campaigns.delete` | covered |
| `GET /agents/campaigns/{campaign_id}` | `campaigns.get` | covered |
| `PATCH /agents/campaigns/{campaign_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/campaigns/{campaign_id}/ab` | `campaigns.ab_results` | covered |
| `POST /agents/campaigns/{campaign_id}/ab/promote` | `campaigns.promote` | covered |
| `GET /agents/campaigns/{campaign_id}/contacts` | `campaigns.contacts` | covered |
| `POST /agents/campaigns/{campaign_id}/contacts` | `campaigns.add_contacts` | covered |
| `POST /agents/campaigns/{campaign_id}/{action}` | `campaigns.action` | covered |
| `GET /agents/carrier-accounts` | `agents.get` | covered |
| `POST /agents/carrier-accounts` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/carrier-accounts/{account_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/carrier-accounts/{account_id}/available` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/carrier-accounts/{account_id}/buy` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/carrier-accounts/{account_id}/import` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/carrier-accounts/{account_id}/numbers` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/carrier-accounts/{account_id}/test` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/compliance/check` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/compliance/india` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/compliance/india/application` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PUT /agents/compliance/india/application` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/compliance/india/application/reopen` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/compliance/india/application/submit` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/compliance/india/documents` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/compliance/india/documents/{doc_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/compliance/india/documents/{doc_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/compliance/numbers/{number_id}/series` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/compliance/suppression` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/compliance/suppression` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/compliance/suppression` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/dispositions` | `agents.get` | covered |
| `POST /agents/dispositions` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/dispositions/{disposition_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/dispositions/{disposition_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PATCH /agents/dispositions/{disposition_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/dispositions/{disposition_id}/test` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/facets` | `agents.get` | covered |
| `POST /agents/from-template/{template_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/generate` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/handoffs` | `agents.get` | covered |
| `GET /agents/handoffs/departments` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/handoffs/{handoff_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/handoffs/{handoff_id}/accept` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/handoffs/{handoff_id}/resolve` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/integrations` | `agents.get` | covered |
| `POST /agents/integrations` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/integrations/connectors` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/integrations/mcp-servers` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/integrations/mcp-servers` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/integrations/mcp-servers/{server_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/integrations/mcp-servers/{server_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/integrations/mcp-servers/{server_id}/discover` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/integrations/mcp-servers/{server_id}/test` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/integrations/{integration_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/integrations/{integration_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/integrations/{integration_id}/test` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/keywords/suggest` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/knowledge` | `knowledge.list` | covered |
| `POST /agents/knowledge` | `knowledge.create` | covered |
| `DELETE /agents/knowledge/{kb_id}` | `knowledge.delete` | covered |
| `GET /agents/knowledge/{kb_id}` | `knowledge.get` | covered |
| `POST /agents/knowledge/{kb_id}/search` | `knowledge.search` | covered |
| `GET /agents/knowledge/{kb_id}/sources` | `knowledge.sources` | covered |
| `POST /agents/knowledge/{kb_id}/sources/file` | `knowledge.upload_file` | covered |
| `POST /agents/knowledge/{kb_id}/sources/text` | `knowledge.add_text` | covered |
| `POST /agents/knowledge/{kb_id}/sources/url` | `knowledge.add_url` | covered |
| `DELETE /agents/knowledge/{kb_id}/sources/{source_id}` | `knowledge.delete_source` | covered |
| `GET /agents/models` | `agents.models` | covered |
| `GET /agents/monitoring` | `agents.get` | covered |
| `GET /agents/numbers` | `numbers.list` | covered |
| `POST /agents/numbers` | `numbers.buy` | covered |
| `GET /agents/numbers/available` | `numbers.search` | covered |
| `DELETE /agents/numbers/{number_id}` | `numbers.release` | covered |
| `PATCH /agents/numbers/{number_id}` | `numbers.assign` | covered |
| `PATCH /agents/numbers/{number_id}/caller-id` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PUT /agents/numbers/{number_id}/forwarded-from` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/numbers/{number_id}/forwarded-from/{action}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/numbers/{number_id}/route-preview` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/numbers/{number_id}/unblock` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/port-requests` | `agents.get` | covered |
| `POST /agents/port-requests` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/port-requests/{request_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/sessions/{session_id}/messages` | `agents.session_messages` | covered |
| `GET /agents/settings` | `agents.get` | covered |
| `PATCH /agents/settings` | `agents.update` | covered |
| `GET /agents/telephony/providers` | `telephony.providers` | covered |
| `GET /agents/templates` | `agents.get` | covered |
| `GET /agents/templates/mine` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/templates/mine/{template_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/tools` | `agents.get` | covered |
| `GET /agents/voice-providers` | `agents.get` | covered |
| `GET /agents/webhooks` | `agents.get` | covered |
| `POST /agents/webhooks` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/webhooks/events` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/webhooks/{webhook_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/webhooks/{webhook_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PATCH /agents/webhooks/{webhook_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/webhooks/{webhook_id}/deliveries` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/webhooks/{webhook_id}/deliveries/{delivery_id}/resend` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/webhooks/{webhook_id}/enable` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/webhooks/{webhook_id}/health` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/webhooks/{webhook_id}/rotate-secret` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/webhooks/{webhook_id}/test` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/whatsapp/channels` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/whatsapp/channels` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/whatsapp/channels/{channel_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/whatsapp/channels/{channel_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PATCH /agents/whatsapp/channels/{channel_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/whatsapp/channels/{channel_id}/conversations` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/whatsapp/channels/{channel_id}/messages` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/whatsapp/channels/{channel_id}/send` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/whatsapp/channels/{channel_id}/send-template` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/whatsapp/channels/{channel_id}/test` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows` | `agents.get` | covered |
| `POST /agents/workflows` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/approvals` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/approvals/{approval_id}/decision` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/approvals/{request_id}/submit` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/assistant/explain` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/assistant/fix` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/assistant/generate` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/expressions/evaluate` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/from-template/{template_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/import` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/live/voice-readiness` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/runs` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/runs/{run_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/runs/{run_id}/cancel` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/runs/{run_id}/inspect` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/runs/{run_id}/replay` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/templates` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/templates/{template_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/validate` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/workflows/{workflow_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/{workflow_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PATCH /agents/workflows/{workflow_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/{workflow_id}/analytics` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/{workflow_id}/chat` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/{workflow_id}/chat/{session_id}/runs/{run_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/{workflow_id}/deployment` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PUT /agents/workflows/{workflow_id}/deployment` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/{workflow_id}/deployment/analytics` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/{workflow_id}/deployment/deploy` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/workflows/{workflow_id}/deployment/token` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/{workflow_id}/deployment/token` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/{workflow_id}/deployment/undeploy` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/workflows/{workflow_id}/draft` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/{workflow_id}/draft` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PUT /agents/workflows/{workflow_id}/draft` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/{workflow_id}/duplicate` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/{workflow_id}/export` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/{workflow_id}/memory` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/{workflow_id}/publish` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/{workflow_id}/run` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/{workflow_id}/test` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/{workflow_id}/versions` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/{workflow_id}/versions/compare` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/workflows/{workflow_id}/versions/{version}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/{workflow_id}/versions/{version}/restore` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/{workflow_id}/voice-sessions` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/workflows/{workflow_id}/webhook-token` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/{agent_id}` | `agents.delete` | covered |
| `GET /agents/{agent_id}` | `agents.get` | covered |
| `PATCH /agents/{agent_id}` | `agents.update` | covered |
| `GET /agents/{agent_id}/analytics` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/{agent_id}/caller-id-pool` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PUT /agents/{agent_id}/caller-id-pool` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/{agent_id}/caller-lookup` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PUT /agents/{agent_id}/caller-lookup` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/{agent_id}/caller-lookup/csv` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/{agent_id}/caller-lookup/csv` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/{agent_id}/caller-lookup/test` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/{agent_id}/chat` | `agents.chat` | covered |
| `POST /agents/{agent_id}/clone` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `DELETE /agents/{agent_id}/draft` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/{agent_id}/draft` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `PUT /agents/{agent_id}/draft` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/{agent_id}/experiments` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/{agent_id}/experiments` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/{agent_id}/experiments/{experiment_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/{agent_id}/experiments/{experiment_id}/promote` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/{agent_id}/experiments/{experiment_id}/stop` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/{agent_id}/live-sessions` | `live_sessions.create` | covered |
| `POST /agents/{agent_id}/publish` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/{agent_id}/save-as-template` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /agents/{agent_id}/sessions` | `agents.sessions` | covered |
| `GET /agents/{agent_id}/versions` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /agents/{agent_id}/versions/{version}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /agents/{agent_id}/versions/{version}/restore` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `POST /public/workflows/{deployment_id}/messages` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |
| `GET /public/workflows/{deployment_id}/messages/{run_id}` | - | skipped: Agents builder / settings endpoint; not wrapped yet (use client.request) |

## Account

| Endpoint | SDK method | Status |
|---|---|---|
| `GET /activities/activity-stats` | - | skipped: not wrapped yet (use client.request) |
| `GET /activities/recent-activities` | - | skipped: not wrapped yet (use client.request) |
| `GET /credits/balance` | `credits.balance` | covered |
| `GET /credits/check/{required_credits}` | - | skipped: not wrapped yet (use client.request) |
| `GET /credits/history` | - | skipped: web-app history screens; not wrapped (use client.request) |
| `GET /credits/purchases` | - | skipped: not wrapped yet (use client.request) |
| `GET /credits/summary` | - | skipped: not wrapped yet (use client.request) |
| `GET /dashboard/analytics` | - | skipped: not wrapped yet (use client.request) |
| `GET /dashboard/recent` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /notifications` | - | skipped: not wrapped yet (use client.request) |
| `GET /notifications` | - | skipped: not wrapped yet (use client.request) |
| `POST /notifications/read-all` | - | skipped: not wrapped yet (use client.request) |
| `GET /notifications/unread-count` | - | skipped: not wrapped yet (use client.request) |
| `DELETE /notifications/{notification_id}` | - | skipped: not wrapped yet (use client.request) |
| `POST /notifications/{notification_id}/read` | - | skipped: not wrapped yet (use client.request) |
