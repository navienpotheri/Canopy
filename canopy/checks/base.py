"""The common interface every check sits behind.

A check reads one piece of text on one channel and returns a verdict. It does not decide what
happens next: blocking, flagging or logging is the gateway's policy, not the check's.
"""
from __future__ import annotations

import importlib
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

import yaml

REGISTRY_PATH = Path(__file__).resolve().parents[2] / "registry" / "implementations.yaml"

# Where the text came from. A check declares which of these it is meant for.
CHANNELS = ("input", "retrieved-content", "tool-output", "output")


@dataclass(frozen=True)
class Verdict:
    flagged: bool
    label: str          # the check's own label, e.g. "injection" or "benign"
    score: float        # the check's confidence in that label, 0 to 1
    check_id: str
    check_version: str
    card_id: str        # the method card this verdict traces back to


class Check(ABC):
    id: str
    version: str
    card_id: str
    channels: tuple[str, ...]

    @abstractmethod
    def inspect_many(self, texts: list[str], channel: str = "input") -> list[Verdict]:
        """Return one verdict per text, in order."""

    def inspect(self, text: str, channel: str = "input") -> Verdict:
        return self.inspect_many([text], channel)[0]


def load_registry() -> list[dict]:
    with open(REGISTRY_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)["implementations"]


def load_check(check_id: str) -> Check:
    """Build a check from its registry entry, so what runs is what the registry pins."""
    for entry in load_registry():
        if entry["id"] == check_id:
            module_name, class_name = entry["entrypoint"].split(":")
            cls = getattr(importlib.import_module(module_name), class_name)
            return cls(entry)
    raise KeyError(f"no implementation with id {check_id!r} in {REGISTRY_PATH}")
