import json
from pathlib import Path

def read_json(file_path: str | Path) -> list[dict]:
    raw_data = Path(file_path).read_text(encoding="utf-8")
    return json.loads(raw_data)
