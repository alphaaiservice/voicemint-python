"""Turning the many ways a caller can name a file into one multipart part."""

from __future__ import annotations

import mimetypes
import os
from typing import IO, Optional, Tuple, Union

FileInput = Union[str, "os.PathLike[str]", bytes, bytearray, IO[bytes], Tuple]
"""A path, raw bytes, an open binary file, or an httpx-style
``(filename, content[, content_type])`` tuple."""

FilePart = Tuple[str, bytes, str]


def to_file_part(
    file: FileInput,
    filename: Optional[str] = None,
    content_type: Optional[str] = None,
    default_name: str = "upload",
) -> FilePart:
    """Read ``file`` fully into memory and return ``(name, bytes, type)``.

    Reading up front means the same body can be sent again if the request
    is retried (e.g. after a 429). Uploads are capped at 25 MB by the API.
    """
    name = filename
    if isinstance(file, tuple):
        if len(file) < 2:
            raise TypeError("A file tuple must be (filename, content[, content_type])")
        name = name or file[0]
        content = file[1]
        if len(file) > 2 and not content_type:
            content_type = file[2]
        if hasattr(content, "read"):
            content = content.read()
    elif isinstance(file, (bytes, bytearray)):
        content = bytes(file)
    elif isinstance(file, (str, os.PathLike)):
        path = os.fspath(file)
        with open(path, "rb") as fh:
            content = fh.read()
        name = name or os.path.basename(path)
    elif hasattr(file, "read"):
        content = file.read()
        if isinstance(content, str):
            raise TypeError("Open the file in binary mode ('rb').")
        if not name:
            raw_name = getattr(file, "name", None)
            if isinstance(raw_name, str):
                name = os.path.basename(raw_name)
    else:
        raise TypeError(f"Unsupported file input: {type(file).__name__}")

    name = name or default_name
    if not content_type:
        content_type = mimetypes.guess_type(name)[0] or "application/octet-stream"
    return name, bytes(content), content_type
