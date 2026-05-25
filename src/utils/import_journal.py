"""Journal des imports RH — traçabilité (fichier JSON local)."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from src.utils.helpers import PROJECT_ROOT

LOG_PATH = PROJECT_ROOT / "data" / "import_log.json"


def _load() -> List[Dict[str, Any]]:
    if not LOG_PATH.exists():
        return []
    try:
        with open(LOG_PATH, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def append_import_log(entry: Dict[str, Any]) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    logs = _load()
    entry.setdefault("timestamp", datetime.now().isoformat())
    logs.append(entry)
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(logs[-50:], f, indent=2, ensure_ascii=False)


def get_import_history(limit: int = 10) -> List[Dict[str, Any]]:
    return list(reversed(_load()[-limit:]))
