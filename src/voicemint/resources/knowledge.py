"""Knowledge bases: ``/agents/knowledge`` (backend/app/api/endpoints/agents/knowledge.py).

Sources are ingested in the background: add_* returns the source with
``status: "processing"``; poll :meth:`Knowledge.sources` until it is
``"ready"`` (or ``"failed"``, with ``error``).
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from .._files import FileInput, to_file_part
from ..types import Deleted, KbHitList, KbSource, KbSourceList, KnowledgeBase, KnowledgeBaseList
from ._base import AsyncResource, SyncResource, fields, seg

_ROOT = "/agents/knowledge"


def _kb(kb_id: str) -> str:
    return f"{_ROOT}/{seg(kb_id)}"


def _file_parts(file: FileInput, filename: Optional[str], content_type: Optional[str]) -> Dict[str, Any]:
    return {"file": to_file_part(file, filename, content_type)}


class Knowledge(SyncResource):
    def list(self) -> KnowledgeBaseList:
        """``GET /agents/knowledge`` → ``{"items": [KnowledgeBase]}``."""
        return self._client.request("GET", _ROOT)

    def get(self, kb_id: str) -> KnowledgeBase:
        """``GET /agents/knowledge/{kb_id}``."""
        return self._client.request("GET", _kb(kb_id))

    def create(self, name: str, description: Optional[str] = None) -> KnowledgeBase:
        """``POST /agents/knowledge``."""
        return self._client.request("POST", _ROOT, json=fields(name=name, description=description))

    def delete(self, kb_id: str) -> Deleted:
        """``DELETE /agents/knowledge/{kb_id}``."""
        return self._client.request("DELETE", _kb(kb_id))

    def sources(self, kb_id: str) -> KbSourceList:
        """``GET /agents/knowledge/{kb_id}/sources``."""
        return self._client.request("GET", f"{_kb(kb_id)}/sources")

    def add_text(self, kb_id: str, title: str, text: str) -> KbSource:
        """``POST /agents/knowledge/{kb_id}/sources/text`` (202)."""
        return self._client.request("POST", f"{_kb(kb_id)}/sources/text", json={"title": title, "text": text})

    def add_url(self, kb_id: str, url: str) -> KbSource:
        """``POST /agents/knowledge/{kb_id}/sources/url`` (202). One page, not a crawl."""
        return self._client.request("POST", f"{_kb(kb_id)}/sources/url", json={"url": url})

    def upload_file(
        self,
        kb_id: str,
        file: FileInput,
        *,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> KbSource:
        """``POST /agents/knowledge/{kb_id}/sources/file`` — multipart field
        ``file``, max 25 MB (413 above). ``file`` is a path, bytes, an open
        binary file or a ``(filename, content[, content_type])`` tuple."""
        return self._client.request(
            "POST", f"{_kb(kb_id)}/sources/file", files=_file_parts(file, filename, content_type)
        )

    def delete_source(self, kb_id: str, source_id: str) -> Deleted:
        """``DELETE /agents/knowledge/{kb_id}/sources/{source_id}``."""
        return self._client.request("DELETE", f"{_kb(kb_id)}/sources/{seg(source_id)}")

    def search(self, kb_id: str, query: str, top_k: int = 5) -> KbHitList:
        """``POST /agents/knowledge/{kb_id}/search`` → ``{"items": [KbHit]}`` (top_k 1-20)."""
        return self._client.request("POST", f"{_kb(kb_id)}/search", json={"query": query, "top_k": top_k})


class AsyncKnowledge(AsyncResource):
    async def list(self) -> KnowledgeBaseList:
        return await self._client.request("GET", _ROOT)

    async def get(self, kb_id: str) -> KnowledgeBase:
        return await self._client.request("GET", _kb(kb_id))

    async def create(self, name: str, description: Optional[str] = None) -> KnowledgeBase:
        return await self._client.request("POST", _ROOT, json=fields(name=name, description=description))

    async def delete(self, kb_id: str) -> Deleted:
        return await self._client.request("DELETE", _kb(kb_id))

    async def sources(self, kb_id: str) -> KbSourceList:
        return await self._client.request("GET", f"{_kb(kb_id)}/sources")

    async def add_text(self, kb_id: str, title: str, text: str) -> KbSource:
        return await self._client.request(
            "POST", f"{_kb(kb_id)}/sources/text", json={"title": title, "text": text}
        )

    async def add_url(self, kb_id: str, url: str) -> KbSource:
        return await self._client.request("POST", f"{_kb(kb_id)}/sources/url", json={"url": url})

    async def upload_file(
        self,
        kb_id: str,
        file: FileInput,
        *,
        filename: Optional[str] = None,
        content_type: Optional[str] = None,
    ) -> KbSource:
        return await self._client.request(
            "POST", f"{_kb(kb_id)}/sources/file", files=_file_parts(file, filename, content_type)
        )

    async def delete_source(self, kb_id: str, source_id: str) -> Deleted:
        return await self._client.request("DELETE", f"{_kb(kb_id)}/sources/{seg(source_id)}")

    async def search(self, kb_id: str, query: str, top_k: int = 5) -> KbHitList:
        return await self._client.request(
            "POST", f"{_kb(kb_id)}/search", json={"query": query, "top_k": top_k}
        )
