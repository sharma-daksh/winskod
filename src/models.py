from dataclasses import dataclass, asdict
from typing import Optional
import json


@dataclass
class CommandResult:
    intent: str
    confidence: float
    command: str
    location: Optional[str] = None
    target: Optional[str] = None
    destination: Optional[str] = None
    new_name: Optional[str] = None
    items: list[str] | None = None
    requires_confirmation: bool = False
    ambiguous: bool = False
    ambiguity_reason: Optional[str] = None
    normalized_input: Optional[str] = None

    def __post_init__(self):
        if self.items is None:
            self.items = []

    def to_dict(self):
        return asdict(self)

    def to_json(self):
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)
