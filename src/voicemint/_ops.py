"""Write a resource method once, run it sync or async.

A resource method is a generator that *yields* what it needs done and gets
the answer back:

- ``yield Req(...)``   -> an API request; the parsed body (or the
  ``httpx.Response`` with ``raw=True``) is sent back in;
- ``yield Sleep(s)``   -> wait ``s`` seconds (the client's sleep, so tests
  can fake it).

:func:`sync_resource` / :func:`async_resource` turn a class of such
generator methods into a :class:`~voicemint.VoiceMint` /
:class:`~voicemint.AsyncVoiceMint` resource, so the two clients can never
drift apart. Plain (non-generator) public methods are copied unchanged.
"""

from __future__ import annotations

import functools
import inspect
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Generator, Mapping, Optional, Type

import httpx

Op = Generator[Any, Any, Any]


@dataclass
class Req:
    method: str
    path: str
    json: Any = None
    params: Optional[Mapping[str, Any]] = None
    files: Any = None
    data: Optional[Mapping[str, Any]] = None
    headers: Optional[Mapping[str, str]] = None
    raw: bool = False
    #: ``False`` for a plain GET of a URL outside the API (e.g. a signed
    #: storage link): the API key is not sent there.
    auth: bool = True
    extra: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Sleep:
    seconds: float


def _sync_step(client: Any, item: Any) -> Any:
    if isinstance(item, Sleep):
        client._sleep(item.seconds)
        return None
    if isinstance(item, Req):
        if not item.auth:
            response = client._http.request("GET", item.path, headers=dict(item.headers or {}))
            if response.status_code >= 400:
                raise client._error(response)
            return response
        return client.request(
            item.method,
            item.path,
            json=item.json,
            params=item.params,
            files=item.files,
            data=item.data,
            headers=item.headers,
            raw=item.raw,
        )
    raise TypeError(f"Unexpected operation step: {item!r}")


async def _async_step(client: Any, item: Any) -> Any:
    if isinstance(item, Sleep):
        await client._sleep(item.seconds)
        return None
    if isinstance(item, Req):
        if not item.auth:
            response = await client._http.request("GET", item.path, headers=dict(item.headers or {}))
            if response.status_code >= 400:
                await response.aread()
                raise client._error(response)
            await response.aread()
            return response
        return await client.request(
            item.method,
            item.path,
            json=item.json,
            params=item.params,
            files=item.files,
            data=item.data,
            headers=item.headers,
            raw=item.raw,
        )
    raise TypeError(f"Unexpected operation step: {item!r}")


def run_sync(client: Any, op: Op) -> Any:
    try:
        item = next(op)
        while True:
            try:
                result = _sync_step(client, item)
            except Exception as exc:  # hand API errors to the operation (e.g. 404 while polling)
                item = op.throw(exc)
            else:
                item = op.send(result)
    except StopIteration as stop:
        return stop.value


async def run_async(client: Any, op: Op) -> Any:
    try:
        item = next(op)
        while True:
            try:
                result = await _async_step(client, item)
            except Exception as exc:
                item = op.throw(exc)
            else:
                item = op.send(result)
    except StopIteration as stop:
        return stop.value


def _public_generators(ops: type) -> Dict[str, Callable[..., Op]]:
    out: Dict[str, Callable[..., Op]] = {}
    for klass in reversed(ops.__mro__):
        for name, value in vars(klass).items():
            if not name.startswith("_") and inspect.isgeneratorfunction(value):
                out[name] = value
    return out


class _Bound:
    """Base of generated resources: holds the client and builds children."""

    _children: Dict[str, type] = {}
    _mode = "sync"

    def __init__(self, client: Any) -> None:
        self._client = client
        for attr, child_ops in self._children.items():
            factory = sync_resource if self._mode == "sync" else async_resource
            setattr(self, attr, factory(child_ops)(client))


def _make(ops: type, mode: str) -> type:
    namespace: Dict[str, Any] = {"_mode": mode, "__doc__": ops.__doc__, "__module__": ops.__module__}
    for name, gen in _public_generators(ops).items():
        if mode == "sync":

            def method(self: Any, *args: Any, __gen: Callable[..., Op] = gen, **kwargs: Any) -> Any:
                return run_sync(self._client, __gen(self, *args, **kwargs))

        else:

            async def method(self: Any, *args: Any, __gen: Callable[..., Op] = gen, **kwargs: Any) -> Any:
                return await run_async(self._client, __gen(self, *args, **kwargs))

        functools.update_wrapper(method, gen)
        namespace[name] = method
    prefix = "" if mode == "sync" else "Async"
    name = prefix + ops.__name__.lstrip("_").replace("Ops", "")
    return type(name, (ops, _Bound), namespace)


_cache: Dict[tuple, type] = {}


def sync_resource(ops: Type[Any]) -> type:
    key = (ops, "sync")
    if key not in _cache:
        _cache[key] = _make(ops, "sync")
    return _cache[key]


def async_resource(ops: Type[Any]) -> type:
    key = (ops, "async")
    if key not in _cache:
        _cache[key] = _make(ops, "async")
    return _cache[key]


def is_response(value: Any) -> bool:
    return isinstance(value, httpx.Response)
