from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any


DEFAULT_REGISTRY_PATH = Path("config/adapter-registry.json")


@lru_cache(maxsize=4)
def load_adapter_registry(path: str = str(DEFAULT_REGISTRY_PATH)) -> dict[str, Any]:
    registry_path = Path(path)
    if not registry_path.exists():
        return {"adapters": []}
    return json.loads(registry_path.read_text(encoding="utf-8"))
