import json
from pathlib import Path

def read_json(file_path: str | Path) -> list[dict]:
    path = Path(file_path)
    raw_data = path.read_text(encoding="utf-8")
    try:
        return json.loads(raw_data)
    except json.JSONDecodeError as error:
        raise json.JSONDecodeError(f"{path}: {error.msg}", error.doc, error.pos) from error
