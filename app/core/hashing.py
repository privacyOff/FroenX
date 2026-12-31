"""Bounded-memory SHA-256 hashing for evidence and recovered files."""

from __future__ import annotations

import hashlib
import hmac
import re
from pathlib import Path
from typing import BinaryIO

DEFAULT_CHUNK_SIZE = 4 * 1024 * 1024
_SHA256_PATTERN = re.compile(r"^[0-9a-fA-F]{64}$")


class HashService:
    """Calculate and verify SHA-256 digests using streaming reads."""

    def sha256_file(self, path: str | Path, chunk_size: int = DEFAULT_CHUNK_SIZE) -> str:
        self._validate_chunk_size(chunk_size)
        file_path = Path(path)
        try:
            with file_path.open("rb") as stream:
                return self.sha256_stream(stream, chunk_size)
        except OSError as exc:
            raise OSError(f"Unable to hash file: {file_path}") from exc

    def sha256_stream(self, stream: BinaryIO, chunk_size: int = DEFAULT_CHUNK_SIZE) -> str:
        self._validate_chunk_size(chunk_size)
        digest = hashlib.sha256()
        while True:
            chunk = stream.read(chunk_size)
            if not chunk:
                break
            if not isinstance(chunk, bytes):
                raise TypeError("sha256_stream requires a binary stream.")
            digest.update(chunk)
        return digest.hexdigest()

    @staticmethod
    def verify_sha256(actual: str, expected: str) -> bool:
        if not isinstance(actual, str) or not isinstance(expected, str):
            return False
        if not _SHA256_PATTERN.fullmatch(actual) or not _SHA256_PATTERN.fullmatch(expected):
            return False
        return hmac.compare_digest(actual.lower(), expected.lower())

    @staticmethod
    def _validate_chunk_size(chunk_size: int) -> None:
        if isinstance(chunk_size, bool) or not isinstance(chunk_size, int) or chunk_size <= 0:
            raise ValueError("chunk_size must be a positive integer")
