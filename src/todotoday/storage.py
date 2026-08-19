import json
import os
from pathlib import Path


class StoreError(Exception):
    """Raised when the store file exists but cannot be read as valid JSON."""


def default_store_path() -> Path:
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg) if xdg else Path.home() / ".local" / "share"
    return base / "todotoday" / "todo.json"


def load(path: Path) -> dict:
    if not path.exists():
        return {"next_id": 1, "items": []}
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as exc:
        raise StoreError(
            f"Store file at {path} is not valid JSON. "
            "Fix or remove it, then try again."
        ) from exc


def save(path: Path, store: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2)
        f.write("\n")


def add_item(store: dict, *, name: str, list: str, type: str,
             due: str | None, desc: str) -> dict:
    item = {
        "id": store["next_id"],
        "name": name,
        "list": list,
        "type": type,
        "due": due,
        "desc": desc,
        "done": False,
    }
    store["next_id"] += 1
    store["items"].append(item)
    return item


def find_item(store: dict, id: int) -> dict | None:
    for item in store["items"]:
        if item["id"] == id:
            return item
    return None


def update_item(store: dict, id: int, **fields) -> dict | None:
    item = find_item(store, id)
    if item is None:
        return None
    item.update(fields)
    return item


def delete_item(store: dict, id: int) -> bool:
    item = find_item(store, id)
    if item is None:
        return False
    store["items"].remove(item)
    return True
