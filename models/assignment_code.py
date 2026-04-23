"""Assignment code metadata placeholder for later phases."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class AssignmentCode:
    code: str
    is_er: bool = False
