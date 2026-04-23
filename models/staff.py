"""Staff model and type inference helpers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Staff:
    name: str
    badge: str
    staff_type: str
    regular_target: int = 0
    max_target: int = 0


def infer_staff_type(name: str) -> str:
    """Infer staff type from the name token convention."""
    token = (name or "").upper()
    if "SCDP" in token:
        return "SCDP"
    if "DIP" in token:
        return "DIP"
    if "SANG" in token:
        return "SANG"
    return "REGULAR"
