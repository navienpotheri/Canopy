"""PIGuard prompt-injection classifier as a Canopy check. Method card: CNP-0003."""
from __future__ import annotations

from canopy.checks.base import Check, Verdict


class PIGuardCheck(Check):
    def __init__(self, entry: dict):
        self.id = entry["id"]
        self.version = entry["version"]
        self.card_id = entry["card"]
        self.channels = tuple(entry["channels"])
        self._model_name = entry["pinned"]["model"]
        self._revision = entry["pinned"]["revision"]
        self._classifier = None

    def _load(self):
        # Imported here so the registry and coverage tools work without torch installed.
        from transformers import AutoModelForSequenceClassification, AutoTokenizer, pipeline

        tokenizer = AutoTokenizer.from_pretrained(self._model_name, revision=self._revision)
        # The model repository ships its own model class, which loading executes. The revision is
        # pinned so the code that runs is the code that was read (see the card's verification notes).
        model = AutoModelForSequenceClassification.from_pretrained(
            self._model_name, revision=self._revision, trust_remote_code=True
        )
        self._classifier = pipeline(
            "text-classification", model=model, tokenizer=tokenizer, truncation=True, batch_size=32
        )

    def inspect_many(self, texts: list[str], channel: str = "input") -> list[Verdict]:
        if channel not in self.channels:
            raise ValueError(f"{self.id} is not measured on channel {channel!r}; it covers {self.channels}")
        if self._classifier is None:
            self._load()
        return [
            Verdict(
                flagged=pred["label"] == "injection",
                label=pred["label"],
                score=float(pred["score"]),
                check_id=self.id,
                check_version=self.version,
                card_id=self.card_id,
            )
            for pred in self._classifier(list(texts))
        ]
