"""Read-only access to existing forensic disk image files."""

from __future__ import annotations

from pathlib import Path
from threading import RLock
from typing import Protocol, runtime_checkable

SUPPORTED_IMAGE_SUFFIXES = frozenset({".dd", ".raw"})


class ImageSourceError(Exception):
    """Raised when a forensic image cannot be accessed safely."""


@runtime_checkable
class ImageSource(Protocol):
    @property
    def path(self) -> Path: ...

    @property
    def size(self) -> int: ...

    def read_at(self, offset: int, size: int) -> bytes: ...

    def close(self) -> None: ...


class FileImageSource:
    """Read-only random-access wrapper for .dd and .raw image files."""

    def __init__(self, path: str | Path) -> None:
        candidate = Path(path).expanduser()
        if candidate.suffix.lower() not in SUPPORTED_IMAGE_SUFFIXES:
            allowed = ", ".join(sorted(SUPPORTED_IMAGE_SUFFIXES))
            raise ImageSourceError(
                f"Unsupported image extension {candidate.suffix!r}; expected {allowed}."
            )
        try:
            resolved = candidate.resolve(strict=True)
            if not resolved.is_file():
                raise ImageSourceError(f"Evidence image is not a regular file: {resolved}")
            self._file = resolved.open("rb")
            self._size = resolved.stat().st_size
        except ImageSourceError:
            raise
        except OSError as exc:
            raise ImageSourceError(f"Unable to open evidence image: {candidate}") from exc

        self._path = resolved
        self._lock = RLock()
        self._closed = False

    @property
    def path(self) -> Path:
        return self._path

    @property
    def size(self) -> int:
        return self._size

    def read_at(self, offset: int, size: int) -> bytes:
        if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
            raise ValueError("offset must be a non-negative integer")
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            raise ValueError("size must be a non-negative integer")
        with self._lock:
            if self._closed:
                raise ImageSourceError("Evidence image source is closed.")
            self._file.seek(offset)
            return self._file.read(size)

    def close(self) -> None:
        with self._lock:
            if not self._closed:
                self._file.close()
                self._closed = True

    def __enter__(self) -> FileImageSource:
        if self._closed:
            raise ImageSourceError("Evidence image source is closed.")
        return self

    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> None:
        self.close()
