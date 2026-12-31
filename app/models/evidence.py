"""Evidence metadata model."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path


class ImageFormat(StrEnum):
    DD = "DD"
    RAW = "RAW"


@dataclass(slots=True)
class Evidence:
    id: int | None
    case_id: int
    filename: str
    source_path: str
    image_format: ImageFormat
    size_bytes: int
    sha256: str
    added_at: datetime
    status: str = "registered"

    @classmethod
    def from_path(
        cls, path: str | Path, *, case_id: int, sha256: str, added_at: datetime
    ) -> Evidence:
        source = Path(path).expanduser().resolve(strict=True)
        suffix = source.suffix.lower()
        if suffix == ".dd":
            image_format = ImageFormat.DD
        elif suffix == ".raw":
            image_format = ImageFormat.RAW
        else:
            raise ValueError(f"Unsupported evidence image extension: {suffix}")
        if not source.is_file():
            raise ValueError("Evidence source must be a regular file.")
        return cls(
            id=None,
            case_id=case_id,
            filename=source.name,
            source_path=str(source),
            image_format=image_format,
            size_bytes=source.stat().st_size,
            sha256=sha256,
            added_at=added_at,
        )
