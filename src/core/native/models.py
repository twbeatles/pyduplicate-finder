from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NativeHashResult:
    path: str
    size: int
    mtime: float
    digest: str | None
    status: str  # "ok", "cancelled", "error"
    error: str | None = None
