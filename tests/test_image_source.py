from pathlib import Path
import pytest
from app.core.image_source import FileImageSource, ImageSourceError


def test_opens_dd_image_read_only_and_reads_at_offsets(tmp_path: Path) -> None:
    image = tmp_path / "sample.dd"
    image.write_bytes(b"0123456789")
    with FileImageSource(image) as source:
        assert source.path == image.resolve()
        assert source.size == 10
        assert source.read_at(2, 4) == b"2345"
        assert source.read_at(8, 10) == b"89"
        assert source.read_at(10, 5) == b""
    assert source._file.closed


def test_accepts_raw_extension_case_insensitively(tmp_path: Path) -> None:
    image = tmp_path / "sample.RAW"
    image.write_bytes(b"raw")
    with FileImageSource(image) as source:
        assert source.read_at(0, 3) == b"raw"


@pytest.mark.parametrize("suffix", [".img", ".E01", ".txt", ""])
def test_rejects_unsupported_extensions(tmp_path: Path, suffix: str) -> None:
    image = tmp_path / f"sample{suffix}"
    image.write_bytes(b"data")
    with pytest.raises(ImageSourceError, match="Unsupported image extension"):
        FileImageSource(image)


def test_rejects_missing_image(tmp_path: Path) -> None:
    with pytest.raises(ImageSourceError, match="Unable to open"):
        FileImageSource(tmp_path / "missing.dd")


@pytest.mark.parametrize("offset,size", [(-1, 1), (0, -1), (True, 1), (0, False)])
def test_rejects_invalid_read_ranges(tmp_path: Path, offset: int, size: int) -> None:
    image = tmp_path / "sample.raw"
    image.write_bytes(b"data")
    with FileImageSource(image) as source:
        with pytest.raises(ValueError):
            source.read_at(offset, size)


def test_read_after_close_fails(tmp_path: Path) -> None:
    image = tmp_path / "sample.dd"
    image.write_bytes(b"data")
    source = FileImageSource(image)
    source.close()
    with pytest.raises(ImageSourceError, match="closed"):
        source.read_at(0, 1)


def test_source_bytes_are_unchanged(tmp_path: Path) -> None:
    image = tmp_path / "sample.dd"
    original = b"immutable evidence"
    image.write_bytes(original)
    with FileImageSource(image) as source:
        source.read_at(0, source.size)
    assert image.read_bytes() == original
