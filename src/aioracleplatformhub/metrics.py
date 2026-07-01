from __future__ import annotations

from dataclasses import dataclass, field
from time import perf_counter
from typing import Any


@dataclass
class MetricsCollector:
    counters: dict[str, int] = field(default_factory=dict)
    latency_count: int = 0
    latency_total_ms: float = 0
    latency_max_ms: float = 0

    def increment(self, name: str, amount: int = 1) -> None:
        self.counters[name] = self.counters.get(name, 0) + amount

    def observe_latency(self, started_at: float) -> None:
        latency_ms = (perf_counter() - started_at) * 1000
        self.latency_count += 1
        self.latency_total_ms += latency_ms
        self.latency_max_ms = max(self.latency_max_ms, latency_ms)

    def snapshot(self) -> dict[str, Any]:
        avg_latency = self.latency_total_ms / self.latency_count if self.latency_count else 0
        return {
            "counters": dict(sorted(self.counters.items())),
            "latency": {
                "count": self.latency_count,
                "avg_ms": round(avg_latency, 3),
                "max_ms": round(self.latency_max_ms, 3),
            },
        }
