from dataclasses import dataclass, field
from typing import Any


@dataclass
class QueryIntent:
    intent: str
    dataset_id: str
    dataset_title: str
    display_name: str
    filters: dict[str, str]
    unit: str = ""
    value_column: str = "v4_0"
    time_column: str = "Time"
    source_url: str = ""


@dataclass
class ONSObservation:
    time_period: str
    value: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ONSResponse:
    query: QueryIntent
    latest: ONSObservation | None = None
    trend: list[ONSObservation] = field(default_factory=list)
    dataset_info: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

    @property
    def success(self) -> bool:
        return self.error is None and self.latest is not None
