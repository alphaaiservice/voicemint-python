"""Voice Lab, Music, Video, Image, Meet and jobs (0.3.0): every method, sync
and async, against a mocked transport."""

from __future__ import annotations

import asyncio
import inspect
import json
from typing import Any, Callable, List, Optional, Tuple

import httpx
import pytest

from voicemint import AudioResponse, JobFailedError, NotFoundError, WaitTimeoutError

from .conftest import json_response

AUDIO = b"ID3fake-audio"


def audio_response(headers: Optional[dict] = None) -> httpx.Response:
    return httpx.Response(200, content=AUDIO, headers={"content-type": "audio/mpeg", **(headers or {})})


def path(req: httpx.Request) -> str:
    return req.url.raw_path.decode().split("?")[0][len("/api/v1"):]


def params(req: httpx.Request) -> dict:
    return dict(req.url.params)


def multipart(req: httpx.Request) -> Tuple[dict, dict]:
    """(fields, files) of a multipart request: files as {name: (filename, bytes)}."""
    ctype = req.headers["content-type"]
    assert ctype.startswith("multipart/form-data"), ctype
    boundary = ctype.split("boundary=")[1].encode()
    fields: dict = {}
    files: dict = {}
    for part in req.content.split(b"--" + boundary):
        if b"\r\n\r\n" not in part:
            continue
        head, _, body = part.partition(b"\r\n\r\n")
        body = body.rstrip(b"\r\n")
        disp = [h for h in head.decode().split("\r\n") if h.lower().startswith("content-disposition")][0]
        name = disp.split('name="')[1].split('"')[0]
        if 'filename="' in disp:
            files[name] = (disp.split('filename="')[1].split('"')[0], body)
        else:
            fields[name] = body.decode()
    return fields, files


def urlencoded(req: httpx.Request) -> dict:
    assert req.headers["content-type"].startswith("application/x-www-form-urlencoded")
    from urllib.parse import parse_qsl

    return dict(parse_qsl(req.content.decode()))


# (call, method, path, reply) — one row per SDK method. The same table runs
# against the sync and the async client.
Row = Tuple[str, Callable[[Any], Any], str, str, Callable[[], httpx.Response]]

J = lambda body=None: (lambda: json_response(200, body if body is not None else {"ok": True}))  # noqa: E731
A = lambda: audio_response()  # noqa: E731

ROWS: List[Row] = [
    # voices
    ("voices.list", lambda c: c.voices.list(status="completed"), "GET", "/voice-cloning/voices", J([])),
    ("voices.get", lambda c: c.voices.get("v1"), "GET", "/voice-cloning/voice/v1", J({"id": "v1"})),
    ("voices.clone", lambda c: c.voices.clone(b"RIFF", "Asha"), "POST", "/voice-cloning/clone", J()),
    ("voices.delete", lambda c: c.voices.delete("v1"), "DELETE", "/voice-cloning/voice/v1", J()),
    ("voices.speak", lambda c: c.voices.speak("v1", "Hi"), "POST", "/voice-cloning/generate", A),
    ("voices.catalog", lambda c: c.voices.catalog(), "GET", "/voice-profiles/catalog", J()),
    # translation + dubbing
    ("translation.text", lambda c: c.translation.text("Hi", "hi"), "POST", "/translation/translate-text", J()),
    ("translation.audio", lambda c: c.translation.audio(b"a" * 2048, "hi"), "POST",
     "/translation/translate-audio", A),
    ("translation.detect_language", lambda c: c.translation.detect_language("Bonjour"), "POST",
     "/translation/detect-language", J()),
    ("translation.languages", lambda c: c.translation.languages(), "GET", "/translation/languages", J()),
    ("translation.create_audio_job", lambda c: c.translation.create_audio_job(b"a", "hi"), "POST",
     "/translation/translate-audio-job", J({"job_id": "t1", "status": "pending"})),
    ("translation.get_job", lambda c: c.translation.get_job("t1"), "GET", "/translation/job/t1/status", J()),
    ("translation.job_result", lambda c: c.translation.job_result("t1"), "GET", "/translation/job/t1/result", J()),
    ("translation.list_jobs", lambda c: c.translation.list_jobs(limit=5), "GET", "/translation/jobs", J([])),
    ("translation.delete_job", lambda c: c.translation.delete_job("t1"), "DELETE", "/translation/job/t1", J()),
    ("translation.wait_job", lambda c: c.translation.wait_job("t1"), "GET", "/translation/job/t1/status",
     J({"job_id": "t1", "status": "completed"})),
    ("translation.dub", lambda c: c.translation.dub(b"a", "hi", "en"), "POST", "/dubbing/dub", A),
    # audio
    ("audio.isolate", lambda c: c.audio.isolate(b"a", "vocals", filename="a.wav"), "POST",
     "/audio-processing/isolate", J({"jobId": "j1", "status": "pending"})),
    ("audio.get_job", lambda c: c.audio.get_job("j1"), "GET", "/audio-processing/jobs/j1", J()),
    ("audio.cancel_job", lambda c: c.audio.cancel_job("j1"), "DELETE", "/audio-processing/jobs/j1", J()),
    ("audio.wait_job", lambda c: c.audio.wait_job("j1"), "GET", "/audio-processing/jobs/j1",
     J({"jobId": "j1", "status": "completed"})),
    ("audio.download_track", lambda c: c.audio.download_track("j1", "vocals"), "GET",
     "/audio-processing/jobs/j1/tracks/vocals", A),
    ("audio.isolation_presets", lambda c: c.audio.isolation_presets(), "GET",
     "/audio-processing/isolation-presets", J()),
    ("audio.effects", lambda c: c.audio.effects(), "GET", "/voice-effects/effects", J()),
    ("audio.apply_effects", lambda c: c.audio.apply_effects(b"a", ["robot"], filename="a.wav"), "POST",
     "/voice-effects/apply", A),
    ("audio.process", lambda c: c.audio.process(b"a", {"normalize": True}, filename="a.wav"), "POST",
     "/audio-processing/process", A),
    ("audio.convert", lambda c: c.audio.convert(b"a", "mp3", filename="a.wav"), "POST",
     "/audio-processing/convert", A),
    ("audio.info", lambda c: c.audio.info(b"a", filename="a.wav"), "POST", "/audio-processing/info", J()),
    ("audio.formats", lambda c: c.audio.formats(), "GET", "/audio-processing/formats", J()),
    # music
    ("music.generate", lambda c: c.music.generate("ambient"), "POST", "/music-generation/generate", J()),
    ("music.generate_lyria", lambda c: c.music.generate_lyria("lofi"), "POST", "/music/lyria3/generate", J()),
    ("music.history", lambda c: c.music.history(limit=3), "GET", "/music-generation/music-history", J()),
    ("music.get_history_entry", lambda c: c.music.get_history_entry("h1"), "GET",
     "/music-generation/music-history/h1", J()),
    ("music.delete_history_entry", lambda c: c.music.delete_history_entry("h1"), "DELETE",
     "/music-generation/music-history/h1", J()),
    ("music.songs.create", lambda c: c.music.songs.create("a monsoon song"), "POST", "/music/songs", J()),
    ("music.songs.list", lambda c: c.music.songs.list(limit=2), "GET", "/music/songs", J([])),
    ("music.songs.get", lambda c: c.music.songs.get(7), "GET", "/music/songs/7", J({"id": 7})),
    ("music.songs.delete", lambda c: c.music.songs.delete(7), "DELETE", "/music/songs/7", J()),
    ("music.songs.job", lambda c: c.music.songs.job(7, "mj1"), "GET", "/music/songs/7/jobs/mj1", J()),
    ("music.songs.wait", lambda c: c.music.songs.wait(7, job_id="mj1"), "GET", "/music/songs/7",
     J({"id": 7, "status": "completed"})),
    # video
    ("video.generate", lambda c: c.video.generate("a cat"), "POST", "/generate/video", J({"generation_id": "g1"})),
    ("video.models", lambda c: c.video.models(), "GET", "/ai-models/video", J()),
    ("video.create_extended", lambda c: c.video.create_extended("a trip"), "POST", "/generate/extended/video", J()),
    ("video.extended_status", lambda c: c.video.extended_status("w1"), "GET", "/generate/extended/w1/status", J()),
    ("video.dubbing.create_project", lambda c: c.video.dubbing.create_project("Promo"), "POST",
     "/video-dubbing/projects", J()),
    ("video.dubbing.list_projects", lambda c: c.video.dubbing.list_projects(), "GET", "/video-dubbing/projects",
     J([])),
    ("video.dubbing.get_project", lambda c: c.video.dubbing.get_project("p1"), "GET",
     "/video-dubbing/projects/p1", J()),
    ("video.dubbing.delete_project", lambda c: c.video.dubbing.delete_project("p1"), "DELETE",
     "/video-dubbing/projects/p1", J()),
    ("video.dubbing.upload", lambda c: c.video.dubbing.upload("p1", b"mp4"), "POST",
     "/video-dubbing/projects/p1/upload", J()),
    ("video.dubbing.dub", lambda c: c.video.dubbing.dub("p1", "hi"), "POST", "/video-dubbing/projects/p1/dub", J()),
    ("video.dubbing.download", lambda c: c.video.dubbing.download("p1", "hi"), "GET",
     "/video-dubbing/projects/p1/download/hi", A),
    # image
    ("image.generate", lambda c: c.image.generate("a fox"), "POST", "/generate/image", J({"generation_id": "g2"})),
    ("image.edit", lambda c: c.image.edit("remove_bg", asset_id="as1"), "POST", "/generate/image-tool", J()),
    ("image.upload", lambda c: c.image.upload(b"png"), "POST", "/assets/upload", J({"id": "as1"})),
    ("image.models", lambda c: c.image.models(), "GET", "/ai-models/image", J()),
    # jobs
    ("jobs.get", lambda c: c.jobs.get("g1"), "GET", "/generate/g1", J()),
    ("jobs.status", lambda c: c.jobs.status("g1"), "GET", "/generate/g1/status", J()),
    ("jobs.list", lambda c: c.jobs.list(generation_type="video"), "GET", "/generate/", J()),
    ("jobs.cancel", lambda c: c.jobs.cancel("g1"), "POST", "/generate/g1/cancel", J()),
    ("jobs.retry", lambda c: c.jobs.retry("g1"), "POST", "/generate/g1/retry", J()),
    ("jobs.delete", lambda c: c.jobs.delete("g1"), "DELETE", "/generate/g1", J()),
    ("jobs.wait", lambda c: c.jobs.wait("g1"), "GET", "/generate/g1/status",
     J({"generation_id": "g1", "status": "completed", "output_url": "https://cdn.example/x.mp4"})),
    ("jobs.download", lambda c: c.jobs.download("/api/v1/files/audio/s1"), "GET", "/files/audio/s1", A),
    # meet
    ("meet.personas", lambda c: c.meet.personas(search="doc"), "GET", "/meet/personas", J()),
    ("meet.categories", lambda c: c.meet.categories(), "GET", "/meet/categories", J()),
    ("meet.experts.list", lambda c: c.meet.experts.list(), "GET", "/meet/experts", J()),
    ("meet.experts.get", lambda c: c.meet.experts.get("e1"), "GET", "/meet/experts/e1", J()),
    ("meet.experts.create", lambda c: c.meet.experts.create(
        category_id="c1", character_id="ch1", name="Dr A", expertise="Cardiology"), "POST", "/meet/experts", J()),
    ("meet.experts.update", lambda c: c.meet.experts.update("e1", name="Dr B"), "PUT", "/meet/experts/e1", J()),
    ("meet.experts.delete", lambda c: c.meet.experts.delete("e1"), "DELETE", "/meet/experts/e1", J()),
    ("meet.experts.start_session", lambda c: c.meet.experts.start_session("e1"), "POST",
     "/meet/experts/e1/sessions", J({"id": 5})),
    ("meet.experts.sessions", lambda c: c.meet.experts.sessions("e1"), "GET", "/meet/experts/e1/sessions", J()),
    ("meet.meets.list", lambda c: c.meet.meets.list(), "GET", "/meet/meets", J()),
    ("meet.meets.create", lambda c: c.meet.meets.create("ch1", topic="Diet"), "POST", "/meet/meets", J()),
    ("meet.meets.get", lambda c: c.meet.meets.get(5), "GET", "/meet/meets/5", J()),
    ("meet.meets.update", lambda c: c.meet.meets.update(5, title="T"), "PUT", "/meet/meets/5", J()),
    ("meet.meets.delete", lambda c: c.meet.meets.delete(5), "DELETE", "/meet/meets/5", J()),
    ("meet.meets.end", lambda c: c.meet.meets.end(5), "POST", "/meet/meets/5/end", J()),
    ("meet.meets.claims", lambda c: c.meet.meets.claims(5), "GET", "/meet/meets/5/claims", J()),
    ("meet.meets.add_source", lambda c: c.meet.meets.add_source(5, url="https://example.com"), "POST",
     "/meet/meets/5/sources", J()),
    ("meet.meets.remove_source", lambda c: c.meet.meets.remove_source(5, "src_1"), "DELETE",
     "/meet/meets/5/sources/src_1", J()),
    ("meet.meets.set_questions", lambda c: c.meet.meets.set_questions(5, ["Why?"]), "PUT",
     "/meet/meets/5/questions", J()),
    ("meet.meets.create_live_session", lambda c: c.meet.meets.create_live_session(5), "POST",
     "/meet/meets/5/live-sessions", J({"token": "t"})),
]


@pytest.mark.parametrize("name,call,method,expected_path,reply", ROWS, ids=[r[0] for r in ROWS])
def test_every_method_sync(make_client, name, call, method, expected_path, reply):
    client, mock, _ = make_client(reply())
    call(client)
    assert (mock.last.method, path(mock.last)) == (method, expected_path), name
    assert mock.last.headers["authorization"].startswith("Bearer vm_sk_")


@pytest.mark.parametrize("name,call,method,expected_path,reply", ROWS, ids=[r[0] for r in ROWS])
def test_every_method_async(make_async_client, name, call, method, expected_path, reply):
    client, mock, _ = make_async_client(reply())
    result = call(client)
    assert inspect.isawaitable(result), name
    asyncio.run(result)
    assert (mock.last.method, path(mock.last)) == (method, expected_path), name


def test_table_covers_every_public_method():
    """A new method must get a row above."""
    from voicemint import VoiceMint

    client = VoiceMint(api_key="vm_sk_test_x", base_url="https://api.example.test/api/v1")
    found = set()
    for attr in ("voices", "translation", "audio", "music", "video", "image", "jobs", "meet"):
        stack = [(attr, getattr(client, attr))]
        while stack:
            prefix, res = stack.pop()
            for name in dir(res):
                if name.startswith("_"):
                    continue
                value = getattr(res, name)
                if hasattr(value, "_client"):
                    stack.append((f"{prefix}.{name}", value))
                elif callable(value):
                    found.add(f"{prefix}.{name}")
    assert found == {r[0] for r in ROWS}


# ── request bodies ────────────────────────────────────────────────────────


def test_voices_clone_multipart(make_client):
    client, mock, _ = make_client(json_response(200, {"voice_id": "v9", "status": "completed"}))
    out = client.voices.clone(b"RIFFdata", "Asha", description="warm", metadata={"lang": "hi"}, filename="asha.wav")
    assert out["voice_id"] == "v9"
    fields, files = multipart(mock.last)
    assert fields == {"voice_name": "Asha", "description": "warm", "metadata": '{"lang": "hi"}'}
    assert files == {"file": ("asha.wav", b"RIFFdata")}


def test_voices_speak_returns_audio(make_client):
    client, mock, _ = make_client(audio_response())
    out = client.voices.speak("v1", "Namaste", speed=1.2, output_format="wav")
    assert isinstance(out, AudioResponse) and out.content == AUDIO
    assert json.loads(mock.last.content) == {
        "text": "Namaste", "voice_clone_id": "v1", "speed": 1.2, "output_format": "wav"}


def test_translation_text_body(make_client):
    client, mock, _ = make_client(json_response(200, {"translated_text": "नमस्ते"}))
    assert client.translation.text("Hello", "hi", glossary={"VoiceMint": "VoiceMint"})["translated_text"]
    assert json.loads(mock.last.content) == {
        "text": "Hello", "target_language": "hi", "glossary": {"VoiceMint": "VoiceMint"}}


def test_translation_audio_and_dub_use_query_params(make_client):
    client, mock, _ = make_client(audio_response())
    out = client.translation.audio(b"a" * 2048, "hi", source_language="en", preserve_voice=True, filename="in.mp3")
    assert out.content == AUDIO
    assert params(mock.last) == {"target_language": "hi", "source_language": "en", "preserve_voice": "true"}
    assert multipart(mock.last)[1]["file"][0] == "in.mp3"
    client.translation.dub(b"a", "hi", "en", voice="nova")
    assert params(mock.last) == {"source_language": "en", "target_language": "hi", "voice": "nova"}


def test_translation_job_form_and_wait(make_client):
    client, mock, sleeps = make_client(
        json_response(200, {"job_id": "t1", "status": "processing"}),
        json_response(200, {"job_id": "t1", "status": "completed"}),
    )
    job = client.translation.wait_job("t1")
    assert job["status"] == "completed" and len(mock.requests) == 2 and sleeps == [2.0]
    client2, mock2, _ = make_client(json_response(200, {"job_id": "t2"}))
    client2.translation.create_audio_job(b"a", "hi", preserve_voice=False)
    assert multipart(mock2.last)[0] == {"target_language": "hi", "preserve_voice": "false"}


def test_audio_isolate_form(make_client):
    client, mock, _ = make_client(json_response(200, {"jobId": "j1", "status": "pending", "tracks": []}))
    client.audio.isolate(b"a", "karaoke", options={"quality": "high"}, title="Song", filename="s.mp3")
    fields, files = multipart(mock.last)
    assert fields == {"preset": "karaoke", "options": '{"quality": "high"}', "title": "Song"}
    assert files["file"][0] == "s.mp3"


def test_audio_effects_accept_names_or_dicts(make_client):
    client, mock, _ = make_client(audio_response({"x-history-id": "h1"}))
    out = client.audio.apply_effects(
        b"a", ["robot", {"type": "pitch_shift", "parameters": {"semitones": 3}}], save_to_history=False,
        filename="v.wav")
    assert out.headers["x-history-id"] == "h1"
    fields, _ = multipart(mock.last)
    assert json.loads(fields["effects"]) == [
        {"type": "robot", "parameters": {}}, {"type": "pitch_shift", "parameters": {"semitones": 3}}]
    assert fields["save_to_history"] == "false"


def test_audio_process_and_convert_send_json_options(make_client):
    client, mock, _ = make_client(audio_response())
    client.audio.process(b"a", {"normalize": True, "format": "mp3"}, filename="v.wav")
    assert json.loads(multipart(mock.last)[0]["processing_options"]) == {"normalize": True, "format": "mp3"}
    client.audio.convert(b"a", "flac", options={"sample_rate": 44100}, filename="v.wav")
    assert multipart(mock.last)[0] == {"output_format": "flac", "options": '{"sample_rate": 44100}'}


def test_audio_wait_job_raises_on_failure(make_client):
    client, _, _ = make_client(json_response(200, {"jobId": "j1", "status": "failed", "message": "bad audio"}))
    with pytest.raises(JobFailedError) as exc:
        client.audio.wait_job("j1")
    assert "bad audio" in str(exc.value) and exc.value.job["status"] == "failed"


def test_music_generate_body(make_client):
    client, mock, _ = make_client(json_response(200, {"track_id": "t1", "audio_url": "/x"}))
    client.music.generate("jazz", duration_seconds=20, mood="relaxed", instruments=["piano"])
    assert json.loads(mock.last.content) == {
        "style": "jazz", "duration_seconds": 20, "mood": "relaxed", "instruments": ["piano"]}


def test_music_lyria_is_a_form(make_client):
    client, mock, _ = make_client(json_response(200, {"track_id": "t1"}))
    client.music.generate_lyria("lofi beats", variant="pro", instrumental_only=True)
    assert urlencoded(mock.last) == {"prompt": "lofi beats", "variant": "pro", "instrumental_only": "true"}


def test_songs_wait_reads_job_id_then_polls(make_client):
    client, mock, sleeps = make_client(
        json_response(200, {"id": 7, "status": "generating_music", "music_job_id": "mj1"}),
        json_response(200, {"status": "processing", "audio_url": None}),
        json_response(200, {"status": "completed", "audio_url": "https://cdn.example/s.mp3"}),
        json_response(200, {"id": 7, "status": "completed", "audio_url": "https://cdn.example/s.mp3"}),
    )
    song = client.music.songs.wait(7)
    assert song["status"] == "completed"
    assert [path(r) for r in mock.requests] == [
        "/music/songs/7", "/music/songs/7/jobs/mj1", "/music/songs/7/jobs/mj1", "/music/songs/7"]
    assert sleeps == [5.0]


def test_video_and_image_bodies(make_client):
    client, mock, _ = make_client(json_response(200, {"generation_id": "g1", "status": "pending"}))
    client.video.generate("a cat surfing", duration=8, aspect_ratio="9:16", enhance_prompt=True)
    assert json.loads(mock.last.content) == {
        "prompt": "a cat surfing", "duration": 8, "aspect_ratio": "9:16", "enhance_prompt": True}
    client.image.generate("a fox", width=512, height=768, num_outputs=2)
    assert json.loads(mock.last.content) == {"prompt": "a fox", "width": 512, "height": 768, "num_outputs": 2}
    client.image.edit("upscale_2x", generation_id="g1", parameters={"face": True})
    assert json.loads(mock.last.content) == {
        "tool": "upscale_2x", "generation_id": "g1", "parameters": {"face": True}}


def test_image_edit_needs_exactly_one_source(make_client):
    client, mock, _ = make_client()
    with pytest.raises(ValueError):
        client.image.edit("remove_bg")
    with pytest.raises(ValueError):
        client.image.edit("remove_bg", generation_id="g", asset_id="a")
    assert mock.requests == []


def test_video_dubbing_forms(make_client):
    client, mock, _ = make_client(json_response(200, {"id": "p1"}))
    client.video.dubbing.create_project("Promo")
    assert urlencoded(mock.last) == {"title": "Promo"}
    client.video.dubbing.dub("p1", "ta", voice_id="alloy")
    assert urlencoded(mock.last) == {"target_language": "ta", "voice_id": "alloy"}


def test_jobs_wait_backs_off_then_returns(make_client):
    client, mock, sleeps = make_client(
        json_response(200, {"status": "pending"}),
        json_response(200, {"status": "processing", "progress": 40}),
        json_response(200, {"status": "processing", "progress": 80}),
        json_response(200, {"status": "processing", "progress": 90}),
        json_response(200, {"status": "completed", "output_url": "https://cdn.example/v.mp4"}),
    )
    out = client.jobs.wait("g1", interval=2, max_interval=4)
    assert out["output_url"].endswith("v.mp4")
    assert sleeps == [2.0, 3.0, 4.0, 4.0]


def test_jobs_wait_times_out(make_client):
    client, _, sleeps = make_client(json_response(200, {"status": "processing"}))
    with pytest.raises(WaitTimeoutError) as exc:
        client.jobs.wait("g1", timeout=10, interval=2, max_interval=4)
    assert exc.value.last["status"] == "processing"
    assert sum(sleeps) <= 10


def test_jobs_wait_failed_and_cancelled(make_client):
    for state in ("failed", "cancelled"):
        client, _, _ = make_client(json_response(200, {"status": state, "error_message": "nsfw"}))
        with pytest.raises(JobFailedError):
            client.jobs.wait("g1")


def test_jobs_wait_propagates_404(make_client):
    client, _, _ = make_client(json_response(404, {"detail": "Generation not found"}))
    with pytest.raises(NotFoundError):
        client.jobs.wait("nope")


def test_download_storage_url_without_key(make_client, tmp_path):
    client, mock, _ = make_client(httpx.Response(200, content=b"MP4", headers={"content-type": "video/mp4"}))
    target = tmp_path / "v.mp4"
    out = client.jobs.download("https://storage.example/bucket/v.mp4?sig=1", target)
    assert out == b"MP4" and target.read_bytes() == b"MP4"
    assert str(mock.last.url) == "https://storage.example/bucket/v.mp4?sig=1"
    assert "authorization" not in mock.last.headers


def test_download_api_url_with_key(make_client):
    client, mock, _ = make_client(audio_response())
    client.jobs.download("https://api.example.test/api/v1/music-generation/tracks/t1/download")
    assert mock.last.headers["authorization"].startswith("Bearer ")
    client.jobs.download("/music-generation/tracks/t1/download")
    assert path(mock.last) == "/music-generation/tracks/t1/download"


def test_download_error_is_typed(make_client):
    client, _, _ = make_client(httpx.Response(403, json={"detail": "expired"}))
    with pytest.raises(Exception) as exc:
        client.jobs.download("https://storage.example/x")
    assert getattr(exc.value, "status", None) == 403


def test_meet_bodies(make_client):
    client, mock, _ = make_client(json_response(200, {"id": 5}))
    client.meet.meets.create("ch1", topic="Diet", target_minutes=10)
    assert json.loads(mock.last.content) == {"character_id": "ch1", "topic": "Diet", "target_minutes": 10}
    client.meet.meets.set_questions(5, ["Why?", {"id": "q2", "text": "How?"}])
    assert json.loads(mock.last.content) == {"questions": [{"text": "Why?"}, {"id": "q2", "text": "How?"}]}
    client.meet.meets.add_source(5, url="https://example.com/a")
    assert json.loads(mock.last.content) == {"kind": "url", "url": "https://example.com/a"}
    client.meet.meets.add_source(5, file=b"%PDF", filename="notes.pdf")
    assert multipart(mock.last)[1] == {"file": ("notes.pdf", b"%PDF")}
    with pytest.raises(ValueError):
        client.meet.meets.add_source(5)


def test_async_wait_and_download(make_async_client):
    client, mock, sleeps = make_async_client(
        json_response(200, {"status": "processing"}),
        json_response(200, {"status": "completed", "output_url": "https://storage.example/i.png"}),
        httpx.Response(200, content=b"PNG", headers={"content-type": "image/png"}),
    )

    async def go():
        done = await client.jobs.wait("g1")
        return await client.jobs.download(done["output_url"])

    assert asyncio.run(go()) == b"PNG"
    assert sleeps == [2.0]
    assert "authorization" not in mock.last.headers
