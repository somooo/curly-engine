"""Planner rule model placeholder for later phases."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class PlannerRule:
    badge: str
    regular_target: int
    max_target: int
