"""Meet: experts, voice meets (sessions) and live-session tokens.

Experts (``/meet/experts``) pair a voice persona (``character_id``) with an
area of expertise; starting a session with one creates a *meet*. Meets
(``/meet/meets``) are the sessions themselves: topic, format, grounding
sources, questions, transcript claims. Talking happens over a WebSocket:
mint a single-use token with :meth:`Meets.create_live_session` on your
server and hand it to the browser.

Needs a key with ``meet.read`` / ``meet.write`` (or ``all.*``).
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence, Union

from .._files import FileInput, to_file_part
from .._ops import Op, Req
from ._base import fields, seg


class _ExpertsOps:
    """Experts: a persona with an area of expertise."""

    def list(self, *, category_id: Optional[str] = None) -> Op:
        return (yield Req("GET", "/meet/experts", params=fields(category_id=category_id)))

    def get(self, expert_id: str) -> Op:
        return (yield Req("GET", f"/meet/experts/{seg(expert_id)}"))

    def create(
        self,
        *,
        category_id: str,
        character_id: str,
        name: str,
        expertise: str,
        greeting: Optional[str] = None,
    ) -> Op:
        """``character_id`` is a voice persona (see ``meet.personas()``)."""
        return (
            yield Req(
                "POST",
                "/meet/experts",
                json=fields(
                    category_id=category_id,
                    character_id=character_id,
                    name=name,
                    expertise=expertise,
                    greeting=greeting,
                ),
            )
        )

    def update(
        self,
        expert_id: str,
        *,
        name: Optional[str] = None,
        expertise: Optional[str] = None,
        greeting: Optional[str] = None,
        category_id: Optional[str] = None,
        character_id: Optional[str] = None,
    ) -> Op:
        return (
            yield Req(
                "PUT",
                f"/meet/experts/{seg(expert_id)}",
                json=fields(
                    name=name,
                    expertise=expertise,
                    greeting=greeting,
                    category_id=category_id,
                    character_id=character_id,
                ),
            )
        )

    def delete(self, expert_id: str) -> Op:
        return (yield Req("DELETE", f"/meet/experts/{seg(expert_id)}"))

    def start_session(self, expert_id: str) -> Op:
        """Create a meet with this expert; returns the meet (its ``id`` is
        what :meth:`Meets.create_live_session` takes)."""
        return (yield Req("POST", f"/meet/experts/{seg(expert_id)}/sessions"))

    def sessions(self, expert_id: str) -> Op:
        """Your past sessions with this expert."""
        return (yield Req("GET", f"/meet/experts/{seg(expert_id)}/sessions"))


class _MeetsOps:
    """Meets: one voice session with a persona."""

    def list(self) -> Op:
        return (yield Req("GET", "/meet/meets"))

    def create(
        self,
        character_id: str,
        *,
        topic: Optional[str] = None,
        format: Optional[str] = None,
        language: Optional[str] = None,
        target_minutes: Optional[int] = None,
        strictness: Optional[str] = None,
    ) -> Op:
        """Server defaults: ``format="interview"``, ``target_minutes=12``,
        ``strictness="flag"``."""
        return (
            yield Req(
                "POST",
                "/meet/meets",
                json=fields(
                    character_id=character_id,
                    topic=topic,
                    format=format,
                    language=language,
                    target_minutes=target_minutes,
                    strictness=strictness,
                ),
            )
        )

    def get(self, meet_id: int) -> Op:
        return (yield Req("GET", f"/meet/meets/{seg(meet_id)}"))

    def update(
        self,
        meet_id: int,
        *,
        title: Optional[str] = None,
        topic: Optional[str] = None,
        description: Optional[str] = None,
        format: Optional[str] = None,
        target_minutes: Optional[int] = None,
        strictness: Optional[str] = None,
    ) -> Op:
        return (
            yield Req(
                "PUT",
                f"/meet/meets/{seg(meet_id)}",
                json=fields(
                    title=title,
                    topic=topic,
                    description=description,
                    format=format,
                    target_minutes=target_minutes,
                    strictness=strictness,
                ),
            )
        )

    def delete(self, meet_id: int) -> Op:
        return (yield Req("DELETE", f"/meet/meets/{seg(meet_id)}"))

    def end(self, meet_id: int) -> Op:
        """Finish the meet (summary and claims are produced from the transcript)."""
        return (yield Req("POST", f"/meet/meets/{seg(meet_id)}/end"))

    def claims(self, meet_id: int) -> Op:
        return (yield Req("GET", f"/meet/meets/{seg(meet_id)}/claims"))

    def add_source(
        self,
        meet_id: int,
        *,
        url: Optional[str] = None,
        file: Optional[FileInput] = None,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> Op:
        """Attach a URL or a document the persona should answer from (one of
        the two). The source is recorded with ``status: "indexing"``."""
        if (url is None) == (file is None):
            raise ValueError("Pass exactly one of url or file")
        if url is not None:
            return (yield Req("POST", f"/meet/meets/{seg(meet_id)}/sources", json={"kind": "url", "url": url}))
        return (
            yield Req(
                "POST",
                f"/meet/meets/{seg(meet_id)}/sources",
                files={"file": to_file_part(file, filename, content_type, default_name="document.pdf")},  # type: ignore[arg-type]
            )
        )

    def remove_source(self, meet_id: int, source_id: str) -> Op:
        return (yield Req("DELETE", f"/meet/meets/{seg(meet_id)}/sources/{seg(source_id)}"))

    def set_questions(self, meet_id: int, questions: Sequence[Union[str, Mapping[str, Any]]]) -> Op:
        """Replace the meet's questions: strings or ``{"id"?, "text"}``."""
        items = [{"text": q} if isinstance(q, str) else dict(q) for q in questions]
        return (yield Req("PUT", f"/meet/meets/{seg(meet_id)}/questions", json={"questions": items}))

    def create_live_session(self, meet_id: int) -> Op:
        """A single-use token for a browser or app to open the meet's live
        voice socket (``wss://.../api/v1/meet/meets/{id}/live?token=...``)
        without your secret key. Billed per started minute while connected."""
        return (yield Req("POST", f"/meet/meets/{seg(meet_id)}/live-sessions"))


class _MeetOps:
    """Meet: ``meet.experts``, ``meet.meets``, personas and categories."""

    _children = {"experts": _ExpertsOps, "meets": _MeetsOps}

    def personas(
        self,
        *,
        search: Optional[str] = None,
        category: Optional[str] = None,
        language: Optional[str] = None,
        page: Optional[int] = None,
        page_size: Optional[int] = None,
    ) -> Op:
        """Voice personas (``character_id`` for experts and meets)."""
        return (
            yield Req(
                "GET",
                "/meet/personas",
                params=fields(search=search, category=category, language=language, page=page, page_size=page_size),
            )
        )

    def categories(self) -> Op:
        return (yield Req("GET", "/meet/categories"))
