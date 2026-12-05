"""Video and Image generation, and the generation jobs they share.

Video and image share one generation pipeline:

- ``POST /generate/video`` (VideoGenerationRequest) and ``POST
  /generate/image`` (ImageGenerationRequest) -> ``{"generation_id",
  "status", "message", "estimated_time", "credits_estimated"}``
- ``POST /generate/image-tool`` ``{tool, generation_id | asset_id,
  parameters}`` (upscale, remove background, ...) -> the same
- ``GET /generate/{id}/status`` -> ``{"status", "progress", "output_url",
  "thumbnail_url", "error_message", ...}``; ``GET /generate/{id}`` ·
  ``GET /generate/`` · ``POST /generate/{id}/cancel`` · ``/retry`` ·
  ``DELETE /generate/{id}``
- ``GET /ai-models/video`` · ``GET /ai-models/image``
- ``POST /generate/extended/video`` and ``GET
  /generate/extended/{id}/status`` (videos longer than one clip)
- ``POST /assets/upload`` (multipart) -> an asset, usable as ``asset_id``
  for :meth:`Image.edit`
- Video dubbing projects: ``/video-dubbing/projects`` ...
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Union

from .._files import FileInput, to_file_part
from .._ops import Op, Req
from ._base import fields, form, seg
from ._polling import DEFAULT_INTERVAL, DEFAULT_MAX_INTERVAL, DEFAULT_TIMEOUT, download, poll
from .speech import AudioResponse

#: Tools accepted by :meth:`Image.edit` (``ImageToolRequest.tool``).
IMAGE_TOOLS = (
    "upscale_2x",
    "upscale_4x",
    "remove_bg",
    "style_transfer",
    "variations",
    "face_swap",
    "video_style_transfer",
    "image_caption",
    "img2prompt",
    "colorize",
    "qr_code_art",
    "outpaint",
)


def _prompt_fields(
    enhance_prompt: Optional[bool],
    prompt_context: Optional[str],
    prompt_tone: Optional[str],
    prompt_domain: Optional[str],
) -> dict:
    return fields(
        enhance_prompt=enhance_prompt,
        prompt_context=prompt_context,
        prompt_tone=prompt_tone,
        prompt_domain=prompt_domain,
    )


class _JobsOps:
    """Video / image generation jobs: status, wait, cancel, download."""

    def get(self, generation_id: str) -> Op:
        """The full generation record (prompt, model, outputs, cost)."""
        return (yield Req("GET", f"/generate/{seg(generation_id)}"))

    def status(self, generation_id: str) -> Op:
        """``{"status": "pending" | "processing" | "completed" | "failed" |
        "cancelled", "progress", "output_url", "thumbnail_url",
        "error_message", ...}``"""
        return (yield Req("GET", f"/generate/{seg(generation_id)}/status"))

    def list(
        self,
        *,
        generation_type: Optional[str] = None,
        status: Optional[str] = None,
        project_id: Optional[str] = None,
        skip: Optional[int] = None,
        limit: Optional[int] = None,
    ) -> Op:
        """``{"generations", "total", "skip", "limit"}``; ``generation_type``
        ``video`` | ``image``."""
        return (
            yield Req(
                "GET",
                "/generate/",
                params=fields(
                    generation_type=generation_type, status=status, project_id=project_id, skip=skip, limit=limit
                ),
            )
        )

    def cancel(self, generation_id: str) -> Op:
        return (yield Req("POST", f"/generate/{seg(generation_id)}/cancel"))

    def retry(self, generation_id: str) -> Op:
        """Run a failed generation again; returns the new job."""
        return (yield Req("POST", f"/generate/{seg(generation_id)}/retry"))

    def delete(self, generation_id: str) -> Op:
        return (yield Req("DELETE", f"/generate/{seg(generation_id)}"))

    def wait(
        self,
        generation_id: str,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        interval: float = DEFAULT_INTERVAL,
        max_interval: float = DEFAULT_MAX_INTERVAL,
    ) -> Op:
        """Poll :meth:`status` (2 s, then 1.5x longer each time, at most 15 s
        apart) until ``completed`` and return that status — ``output_url``
        is the result. :class:`~voicemint.JobFailedError` when it failed or
        was cancelled; :class:`~voicemint.WaitTimeoutError` after
        ``timeout`` seconds (the job keeps running)."""
        return (
            yield from poll(
                lambda: _JobsOps.status(self, generation_id),
                label=f"Generation {generation_id}",
                timeout=timeout,
                interval=interval,
                max_interval=max_interval,
            )
        )

    def download(self, url: str, path: Optional[Union[str, Any]] = None) -> Op:
        """Fetch a result file (``output_url``, ``audio_url`` ...) and return
        its bytes; also write them to ``path`` when given. API URLs are
        fetched with your key; other links (signed storage URLs) without it."""
        content: bytes = yield from download(self._client, url)  # type: ignore[attr-defined]
        if path is not None:
            with open(path, "wb") as fh:
                fh.write(content)
        return content


class _VideoDubbingOps:
    """Video dubbing projects: create, upload a video, dub, download the
    dubbed audio track."""

    def create_project(self, title: Optional[str] = None) -> Op:
        return (yield Req("POST", "/video-dubbing/projects", data=form(title=title)))

    def list_projects(self, *, limit: Optional[int] = None) -> Op:
        return (yield Req("GET", "/video-dubbing/projects", params=fields(limit=limit)))

    def get_project(self, project_id: str) -> Op:
        return (yield Req("GET", f"/video-dubbing/projects/{seg(project_id)}"))

    def delete_project(self, project_id: str) -> Op:
        return (yield Req("DELETE", f"/video-dubbing/projects/{seg(project_id)}"))

    def upload(
        self,
        project_id: str,
        file: FileInput,
        *,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> Op:
        """Attach the source video (or audio) to a project."""
        return (
            yield Req(
                "POST",
                f"/video-dubbing/projects/{seg(project_id)}/upload",
                files={"file": to_file_part(file, filename, content_type, default_name="video.mp4")},
            )
        )

    def dub(self, project_id: str, target_language: str, *, voice_id: Optional[str] = None) -> Op:
        """Dub the uploaded video into ``target_language`` (``voice_id``
        default ``nova``); returns the updated project."""
        return (
            yield Req(
                "POST",
                f"/video-dubbing/projects/{seg(project_id)}/dub",
                data=form(target_language=target_language, voice_id=voice_id),
            )
        )

    def download(self, project_id: str, target_language: str) -> Op:
        """The dubbed audio track for one language (:class:`AudioResponse`)."""
        response = yield Req(
            "GET",
            f"/video-dubbing/projects/{seg(project_id)}/download/{seg(target_language)}",
            headers={"Accept": "*/*"},
            raw=True,
        )
        return AudioResponse.from_response(response)


class _VideoOps:
    """Text/image to video, long videos, and video dubbing (``video.dubbing``).
    Generation runs in the background: follow it with ``client.jobs``."""

    _children = {"dubbing": _VideoDubbingOps}

    def generate(
        self,
        prompt: str,
        *,
        model_id: Optional[str] = None,
        duration: Optional[int] = None,
        resolution: Optional[str] = None,
        aspect_ratio: Optional[str] = None,
        fps: Optional[int] = None,
        image_url: Optional[str] = None,
        negative_prompt: Optional[str] = None,
        seed: Optional[int] = None,
        guidance_scale: Optional[float] = None,
        interpolate_output: Optional[bool] = None,
        project_id: Optional[str] = None,
        auto_select_model: Optional[bool] = None,
        quality_priority: Optional[str] = None,
        enhance_prompt: Optional[bool] = None,
        prompt_context: Optional[str] = None,
        prompt_tone: Optional[str] = None,
        prompt_domain: Optional[str] = None,
    ) -> Op:
        """Start a video (server defaults: 5 s, 720p, 16:9, 24 fps).
        ``image_url`` animates an image. Returns ``{"generation_id", ...}``;
        then ``client.jobs.wait(generation_id)``."""
        body = fields(
            prompt=prompt,
            model_id=model_id,
            duration=duration,
            resolution=resolution,
            aspect_ratio=aspect_ratio,
            fps=fps,
            image_url=image_url,
            negative_prompt=negative_prompt,
            seed=seed,
            guidance_scale=guidance_scale,
            interpolate_output=interpolate_output,
            project_id=project_id,
            auto_select_model=auto_select_model,
            quality_priority=quality_priority,
        )
        body.update(_prompt_fields(enhance_prompt, prompt_context, prompt_tone, prompt_domain))
        return (yield Req("POST", "/generate/video", json=body))

    def models(self) -> Op:
        """Video models you can pass as ``model_id``."""
        return (yield Req("GET", "/ai-models/video"))

    def create_extended(
        self,
        prompt: str,
        *,
        target_duration: Optional[int] = None,
        resolution: Optional[str] = None,
        aspect_ratio: Optional[str] = None,
        fps: Optional[int] = None,
        continuation_mode: Optional[str] = None,
        transition_type: Optional[str] = None,
        transition_duration: Optional[float] = None,
        expand_prompts: Optional[bool] = None,
        project_id: Optional[str] = None,
    ) -> Op:
        """A longer video stitched from several clips (``target_duration``
        seconds, default 60). Follow it with :meth:`extended_status`."""
        return (
            yield Req(
                "POST",
                "/generate/extended/video",
                json=fields(
                    prompt=prompt,
                    target_duration=target_duration,
                    resolution=resolution,
                    aspect_ratio=aspect_ratio,
                    fps=fps,
                    continuation_mode=continuation_mode,
                    transition_type=transition_type,
                    transition_duration=transition_duration,
                    expand_prompts=expand_prompts,
                    project_id=project_id,
                ),
            )
        )

    def extended_status(self, workflow_id: str) -> Op:
        return (yield Req("GET", f"/generate/extended/{seg(workflow_id)}/status"))


class _ImageOps:
    """Text to image and image tools. Generation runs in the background:
    follow it with ``client.jobs``."""

    def generate(
        self,
        prompt: str,
        *,
        model_id: Optional[str] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        num_outputs: Optional[int] = None,
        negative_prompt: Optional[str] = None,
        seed: Optional[int] = None,
        guidance_scale: Optional[float] = None,
        num_inference_steps: Optional[int] = None,
        project_id: Optional[str] = None,
        auto_select_model: Optional[bool] = None,
        quality_priority: Optional[str] = None,
        enhance_prompt: Optional[bool] = None,
        prompt_context: Optional[str] = None,
        prompt_tone: Optional[str] = None,
        prompt_domain: Optional[str] = None,
    ) -> Op:
        """Start an image (server default 1024x1024). Returns
        ``{"generation_id", ...}``; then ``client.jobs.wait(generation_id)``."""
        body = fields(
            prompt=prompt,
            model_id=model_id,
            width=width,
            height=height,
            num_outputs=num_outputs,
            negative_prompt=negative_prompt,
            seed=seed,
            guidance_scale=guidance_scale,
            num_inference_steps=num_inference_steps,
            project_id=project_id,
            auto_select_model=auto_select_model,
            quality_priority=quality_priority,
        )
        body.update(_prompt_fields(enhance_prompt, prompt_context, prompt_tone, prompt_domain))
        return (yield Req("POST", "/generate/image", json=body))

    def edit(
        self,
        tool: str,
        *,
        generation_id: Optional[str] = None,
        asset_id: Optional[str] = None,
        parameters: Optional[Mapping[str, Any]] = None,
    ) -> Op:
        """Apply an image tool (``upscale_2x``, ``upscale_4x``, ``remove_bg``,
        ``style_transfer``, ``variations``, ``colorize``, ``outpaint`` ...) to
        one of your generations or an uploaded asset (:meth:`upload`). Exactly
        one of ``generation_id`` / ``asset_id``. Returns a new generation job."""
        if (generation_id is None) == (asset_id is None):
            raise ValueError("Pass exactly one of generation_id or asset_id")
        return (
            yield Req(
                "POST",
                "/generate/image-tool",
                json=fields(
                    tool=tool,
                    generation_id=generation_id,
                    asset_id=asset_id,
                    parameters=dict(parameters) if parameters is not None else None,
                ),
            )
        )

    def upload(
        self, file: FileInput, *, filename: Optional[str] = None, content_type: Optional[str] = None
    ) -> Op:
        """Upload an image (or other media) to your assets; the returned
        asset's id works as ``asset_id`` in :meth:`edit`."""
        return (
            yield Req(
                "POST",
                "/assets/upload",
                files={"file": to_file_part(file, filename, content_type, default_name="image.png")},
            )
        )

    def models(self) -> Op:
        """Image models you can pass as ``model_id``."""
        return (yield Req("GET", "/ai-models/image"))
