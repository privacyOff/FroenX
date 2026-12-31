import hashlib
import io
from pathlib import Path
import pytest
from app.core.hashing import DEFAULT_CHUNK_SIZE, HashService


def test_hashes_file_using_sha256(tmp_path: Path) -> None:
    path = tmp_path / "evidence.raw"
    content = b"ForenX test evidence"
    path.write_bytes(content)
    assert HashService().sha256_file(path) == hashlib.sha256(content).hexdigest()


def test_hash_is_consistent_across_chunk_sizes(tmp_path: Path) -> None:
    path = tmp_path / "evidence.dd"
    path.write_bytes(bytes(range(256)) * 100)
    service = HashService()
    assert service.sha256_file(path, 1) == service.sha256_file(path, 4096)
    assert service.sha256_file(path) == service.sha256_file(path, DEFAULT_CHUNK_SIZE)


def test_hashes_stream_from_current_position() -> None:
    stream = io.BytesIO(b"prefix-payload")
    stream.seek(7)
    expected = hashlib.sha256(b"payload").hexdigest()
    assert HashService().sha256_stream(stream, 3) == expected


def test_verify_sha256_is_case_insensitive() -> None:
    digest = hashlib.sha256(b"abc").hexdigest()
    assert HashService.verify_sha256(digest, digest.upper())


@pytest.mark.parametrize("digest", ["", "abc", "z" * 64, None])
def test_verify_sha256_rejects_invalid_digest(digest: str | None) -> None:
    assert not HashService.verify_sha256("a" * 64, digest)


@pytest.mark.parametrize("chunk_size", [0, -1, True, 1.5])
def test_rejects_invalid_chunk_sizes(chunk_size: int) -> None:
    with pytest.raises(ValueError):
        HashService().sha256_file("unused.raw", chunk_size)
