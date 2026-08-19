# ToDoToday CLI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a simple, readable command-line to-do manager with named lists, item types, due dates, and a cross-list "today" view.

**Architecture:** A single human-readable JSON store holds all items. `storage.py` provides pure-ish functions over an in-memory store dict (plus load/save). `dates.py` parses friendly due-date input to ISO strings. `render.py` turns items into color-coded `rich` tables. Thin `commands/*` functions wire parsed args → storage → render. `args.py`/`cli.py` do argparse dispatch.

**Tech Stack:** Python 3.12, argparse, `rich` (rendering), `python-dateutil` (date parsing), `pytest` (tests).

## Global Constraints

- Package layout: `src/todotoday/` (src layout, installed via `pip install -e .`).
- Entry point: `todotoday = "todotoday.cli:main"`.
- Store location: `~/.local/share/todotoday/todo.json`, honoring `$XDG_DATA_HOME` when set.
- Item types with dedicated colors: `task`=cyan, `event`=magenta, `note`=dim.
- Global monotonically increasing integer `id`; `next_id` persisted and never reused.
- Defaults on add: `list=inbox`, `type=task`, `due=None`, `desc=""`, `done=False`.
- `done` keeps items (struck-through record); `rm` deletes permanently.
- Dependencies declared in `pyproject.toml`: `rich`, `python-dateutil`. Tests use `pytest`.
- All imports absolute from the `todotoday` package (e.g. `from todotoday.storage import ...`), never `from objects...`.

---

### Task 1: Project cleanup and packaging

Remove the stray scaffold files, fix the package init, and declare dependencies so the package installs cleanly. This is a prerequisite for every later task's imports.

**Files:**
- Delete: `src/todotoday/create.py`, `src/todotoday/done.py`, `src/todotoday/utils.py`, `src/todotoday/objects/lists.py`, `src/todotoday/objects/items.py`, `src/todotoday/objects/` (dir), `src/todotoday/commands/add.py`, `src/todotoday/commands/done.py`
- Rename: `src/todotoday/__init_.py` → `src/todotoday/__init__.py`
- Create: `src/todotoday/commands/__init__.py`, `tests/__init__.py`, `tests/conftest.py`
- Modify: `pyproject.toml`

**Interfaces:**
- Consumes: nothing.
- Produces: an installable `todotoday` package with `rich` and `python-dateutil` available; a `tmp_store` pytest fixture returning a `Path` to a non-existent temp store file.

- [ ] **Step 1: Delete stray scaffold files and fix init name**

```bash
git rm src/todotoday/create.py src/todotoday/done.py src/todotoday/utils.py \
       src/todotoday/objects/lists.py src/todotoday/objects/items.py \
       src/todotoday/commands/add.py src/todotoday/commands/done.py
git mv src/todotoday/__init_.py src/todotoday/__init__.py
rmdir src/todotoday/objects 2>/dev/null || true
```

- [ ] **Step 2: Fix `pyproject.toml`**

Replace the whole file with (note: fixes the `build-baced`/`build-backend` typo):

```toml
[project]
name = "todotoday"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = ["rich", "python-dateutil"]

[project.optional-dependencies]
dev = ["pytest"]

[project.scripts]
todotoday = "todotoday.cli:main"

[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"
```

- [ ] **Step 3: Create package/test init files and the shared fixture**

`src/todotoday/commands/__init__.py`: empty file.
`tests/__init__.py`: empty file.

`tests/conftest.py`:

```python
from pathlib import Path

import pytest


@pytest.fixture
def tmp_store(tmp_path) -> Path:
    """Path to a not-yet-created store file inside a temp dir."""
    return tmp_path / "todo.json"
```

- [ ] **Step 4: Install and verify import**

Run: `pip install -e ".[dev]" && python -c "import todotoday; import rich; import dateutil; print('ok')"`
Expected: prints `ok` with no import errors.

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "chore: clean scaffold, fix packaging, declare deps"
```

---

### Task 2: Storage layer

Pure functions over an in-memory store dict, plus load/save and path resolution. The only module that touches the filesystem.

**Files:**
- Create: `src/todotoday/storage.py`
- Test: `tests/test_storage.py`

**Interfaces:**
- Consumes: nothing.
- Produces:
  - `default_store_path() -> Path`
  - `load(path: Path) -> dict` — returns `{"next_id": 1, "items": []}` if file missing.
  - `save(path: Path, store: dict) -> None` — pretty JSON, creates parent dirs.
  - `add_item(store: dict, *, name: str, list: str, type: str, due: str | None, desc: str) -> dict` — returns the created item dict (with assigned `id`, `done=False`).
  - `find_item(store: dict, id: int) -> dict | None`
  - `update_item(store: dict, id: int, **fields) -> dict | None` — updates only given keys; returns updated item or `None`.
  - `delete_item(store: dict, id: int) -> bool`
  - Item dict shape: `{"id", "name", "list", "type", "due", "desc", "done"}`.

- [ ] **Step 1: Write failing tests**

`tests/test_storage.py`:

```python
from pathlib import Path

from todotoday import storage


def test_load_missing_returns_empty(tmp_store):
    store = storage.load(tmp_store)
    assert store == {"next_id": 1, "items": []}


def test_add_item_assigns_incrementing_ids():
    store = {"next_id": 1, "items": []}
    a = storage.add_item(store, name="a", list="inbox", type="task", due=None, desc="")
    b = storage.add_item(store, name="b", list="inbox", type="task", due=None, desc="")
    assert a["id"] == 1 and b["id"] == 2
    assert store["next_id"] == 3
    assert a["done"] is False


def test_next_id_survives_deletion():
    store = {"next_id": 1, "items": []}
    storage.add_item(store, name="a", list="inbox", type="task", due=None, desc="")
    assert storage.delete_item(store, 1) is True
    c = storage.add_item(store, name="c", list="inbox", type="task", due=None, desc="")
    assert c["id"] == 2  # id 1 not reused


def test_find_and_update_and_delete():
    store = {"next_id": 1, "items": []}
    storage.add_item(store, name="a", list="inbox", type="task", due=None, desc="")
    assert storage.find_item(store, 1)["name"] == "a"
    assert storage.find_item(store, 99) is None
    updated = storage.update_item(store, 1, name="renamed", done=True)
    assert updated["name"] == "renamed" and updated["done"] is True
    assert storage.update_item(store, 99, name="x") is None
    assert storage.delete_item(store, 1) is True
    assert storage.delete_item(store, 1) is False


def test_save_then_load_roundtrips(tmp_store):
    store = {"next_id": 1, "items": []}
    storage.add_item(store, name="a", list="work", type="event", due="2026-08-19", desc="d")
    storage.save(tmp_store, store)
    assert tmp_store.exists()
    assert storage.load(tmp_store) == store


def test_default_store_path_honors_xdg(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    p = storage.default_store_path()
    assert p == tmp_path / "todotoday" / "todo.json"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_storage.py -v`
Expected: FAIL (module `todotoday.storage` not found).

- [ ] **Step 3: Implement `storage.py`**

```python
import json
import os
from pathlib import Path


def default_store_path() -> Path:
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg) if xdg else Path.home() / ".local" / "share"
    return base / "todotoday" / "todo.json"


def load(path: Path) -> dict:
    if not path.exists():
        return {"next_id": 1, "items": []}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_storage.py -v`
Expected: PASS (6 tests).

- [ ] **Step 5: Commit**

```bash
git add src/todotoday/storage.py tests/test_storage.py
git commit -m "feat: JSON storage layer"
```

---

### Task 3: Date parsing

Friendly due-date parsing to ISO strings.

**Files:**
- Create: `src/todotoday/dates.py`
- Test: `tests/test_dates.py`

**Interfaces:**
- Consumes: nothing.
- Produces: `parse_due(text: str, *, today: date | None = None) -> str` returning ISO `YYYY-MM-DD`; raises `ValueError` on unparseable input. `today` param is injectable for deterministic tests (defaults to `date.today()`).

- [ ] **Step 1: Write failing tests**

`tests/test_dates.py`:

```python
from datetime import date

import pytest

from todotoday.dates import parse_due


REF = date(2026, 8, 19)  # a Wednesday


def test_today():
    assert parse_due("today", today=REF) == "2026-08-19"


def test_tomorrow():
    assert parse_due("tomorrow", today=REF) == "2026-08-20"


def test_weekday_next_occurrence():
    # Wed -> next Friday is 2026-08-21
    assert parse_due("friday", today=REF) == "2026-08-21"


def test_same_weekday_rolls_to_next_week():
    # Wed -> "wednesday" means next Wednesday, not today
    assert parse_due("wednesday", today=REF) == "2026-08-26"


def test_iso_date():
    assert parse_due("2026-12-25", today=REF) == "2026-12-25"


def test_invalid_raises_valueerror():
    with pytest.raises(ValueError):
        parse_due("not a date", today=REF)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_dates.py -v`
Expected: FAIL (module `todotoday.dates` not found).

- [ ] **Step 3: Implement `dates.py`**

```python
from datetime import date, timedelta

from dateutil import parser as _dtparser

_WEEKDAYS = {
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
    "friday": 4, "saturday": 5, "sunday": 6,
}


def parse_due(text: str, *, today: date | None = None) -> str:
    """Parse friendly due-date input into an ISO YYYY-MM-DD string.

    Accepts 'today', 'tomorrow', weekday names (next occurrence), and
    anything dateutil can parse. Raises ValueError on failure.
    """
    if today is None:
        today = date.today()
    key = text.strip().lower()

    if key == "today":
        return today.isoformat()
    if key == "tomorrow":
        return (today + timedelta(days=1)).isoformat()
    if key in _WEEKDAYS:
        delta = (_WEEKDAYS[key] - today.weekday()) % 7
        delta = delta or 7  # a named weekday always means the *next* one
        return (today + timedelta(days=delta)).isoformat()

    try:
        return _dtparser.parse(text).date().isoformat()
    except (ValueError, OverflowError) as exc:
        raise ValueError(
            f"Could not understand date {text!r}. Try 'today', 'tomorrow', "
            "a weekday (e.g. 'friday'), or an ISO date (2026-12-25)."
        ) from exc
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_dates.py -v`
Expected: PASS (6 tests).

- [ ] **Step 5: Commit**

```bash
git add src/todotoday/dates.py tests/test_dates.py
git commit -m "feat: friendly due-date parsing"
```

---

### Task 4: Rendering

Color-coded `rich` tables and clear empty states. Kept logic-light and smoke-tested (does not raise) rather than asserted character-by-character.

**Files:**
- Create: `src/todotoday/render.py`
- Test: `tests/test_render.py`

**Interfaces:**
- Consumes: item dicts from Task 2.
- Produces:
  - `render_items(items: list[dict], *, title: str, empty_message: str = "Nothing here.") -> None` — prints a table with columns `ID, Name, Type, Due, List, Desc`; done items dim+struck-through; prints `empty_message` when `items` is empty.
  - `render_today(items: list[dict], *, today: str) -> None` — like `render_items` but omits the `Due`-is-empty rows' noise and colors overdue due dates red; `today` is an ISO string used to decide overdue. Empty message: "Nothing due today ✨".
  - `type_style(type: str) -> str` — returns a rich style string for a type.

- [ ] **Step 1: Write failing tests**

`tests/test_render.py`:

```python
from todotoday import render


def _item(**over):
    base = {"id": 1, "name": "a", "list": "inbox", "type": "task",
            "due": None, "desc": "", "done": False}
    base.update(over)
    return base


def test_type_style_known_types():
    assert render.type_style("task") == "cyan"
    assert render.type_style("event") == "magenta"
    assert render.type_style("note") == "dim"


def test_type_style_unknown_type_defaults():
    assert render.type_style("whatever") == "white"


def test_render_items_empty_does_not_raise(capsys):
    render.render_items([], title="inbox")
    out = capsys.readouterr().out
    assert "Nothing here." in out


def test_render_items_with_rows_shows_name(capsys):
    render.render_items([_item(name="Email Sam")], title="inbox")
    out = capsys.readouterr().out
    assert "Email Sam" in out


def test_render_today_empty(capsys):
    render.render_today([], today="2026-08-19")
    out = capsys.readouterr().out
    assert "Nothing due today" in out


def test_render_today_with_rows(capsys):
    render.render_today([_item(name="Overdue", due="2026-08-01")],
                        today="2026-08-19")
    out = capsys.readouterr().out
    assert "Overdue" in out
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_render.py -v`
Expected: FAIL (module `todotoday.render` not found).

- [ ] **Step 3: Implement `render.py`**

```python
from rich.console import Console
from rich.table import Table
from rich.text import Text

_TYPE_STYLES = {"task": "cyan", "event": "magenta", "note": "dim"}
_console = Console()


def type_style(type: str) -> str:
    return _TYPE_STYLES.get(type, "white")


def _name_text(item: dict) -> Text:
    style = "dim strike" if item["done"] else type_style(item["type"])
    return Text(item["name"], style=style)


def _base_table(title: str) -> Table:
    table = Table(title=title, title_justify="left", header_style="bold")
    table.add_column("ID", justify="right", style="bold")
    table.add_column("Name")
    table.add_column("Type")
    table.add_column("Due")
    table.add_column("List")
    table.add_column("Desc", style="dim")
    return table


def render_items(items: list[dict], *, title: str,
                 empty_message: str = "Nothing here.") -> None:
    if not items:
        _console.print(empty_message)
        return
    table = _base_table(title)
    for item in items:
        table.add_row(
            str(item["id"]),
            _name_text(item),
            Text(item["type"], style=type_style(item["type"])),
            item["due"] or "",
            item["list"],
            item["desc"],
        )
    _console.print(table)


def render_today(items: list[dict], *, today: str) -> None:
    if not items:
        _console.print("Nothing due today ✨")
        return
    table = _base_table("Today")
    for item in items:
        due = item["due"] or ""
        due_text = Text(due, style="red") if due and due < today else Text(due)
        table.add_row(
            str(item["id"]),
            _name_text(item),
            Text(item["type"], style=type_style(item["type"])),
            due_text,
            item["list"],
            item["desc"],
        )
    _console.print(table)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_render.py -v`
Expected: PASS (6 tests).

- [ ] **Step 5: Commit**

```bash
git add src/todotoday/render.py tests/test_render.py
git commit -m "feat: rich rendering with type colors and empty states"
```

---

### Task 5: Command functions

The seven thin command functions. Each takes an `argparse.Namespace`, loads the store from `args.store_path`, mutates via `storage`, saves, and renders. Tested by calling with a fake `Namespace` against a temp store.

**Files:**
- Create: `src/todotoday/commands/add.py`, `ls.py`, `lists.py`, `today.py`, `edit.py`, `done.py`, `rm.py`
- Test: `tests/test_commands.py`

**Interfaces:**
- Consumes: `storage` (Task 2), `dates.parse_due` (Task 3), `render` (Task 4). Each `args` has `.store_path: Path` plus the flags its command declares (Task 6).
- Produces (all take `args` and return `int` exit code, 0 success / 1 error):
  - `cmd_add(args)` — args: `text, list, type, due, desc`.
  - `cmd_ls(args)` — args: `list (str|None), all (bool)`.
  - `cmd_lists(args)` — args: none extra.
  - `cmd_today(args)` — args: none extra.
  - `cmd_edit(args)` — args: `id, name, type, due, list, desc` (any may be None).
  - `cmd_done(args)` — args: `id`.
  - `cmd_rm(args)` — args: `id`.

- [ ] **Step 1: Write failing tests**

`tests/test_commands.py`:

```python
from argparse import Namespace
from datetime import date

from todotoday import storage
from todotoday.commands.add import cmd_add
from todotoday.commands.ls import cmd_ls
from todotoday.commands.lists import cmd_lists
from todotoday.commands.today import cmd_today
from todotoday.commands.edit import cmd_edit
from todotoday.commands.done import cmd_done
from todotoday.commands.rm import cmd_rm


def _add(store_path, text="Task A", list="inbox", type="task", due=None, desc=""):
    args = Namespace(store_path=store_path, text=text, list=list,
                     type=type, due=due, desc=desc)
    return cmd_add(args)


def test_add_creates_item(tmp_store):
    assert _add(tmp_store, text="Email Sam", list="work") == 0
    store = storage.load(tmp_store)
    assert len(store["items"]) == 1
    assert store["items"][0]["name"] == "Email Sam"
    assert store["items"][0]["list"] == "work"


def test_add_parses_due(tmp_store):
    args = Namespace(store_path=tmp_store, text="x", list="inbox",
                     type="event", due="2026-12-25", desc="")
    assert cmd_add(args) == 0
    assert storage.load(tmp_store)["items"][0]["due"] == "2026-12-25"


def test_add_bad_due_returns_error(tmp_store):
    args = Namespace(store_path=tmp_store, text="x", list="inbox",
                     type="task", due="nonsense", desc="")
    assert cmd_add(args) == 1
    assert storage.load(tmp_store)["items"] == []


def test_ls_default_and_specific(tmp_store):
    _add(tmp_store, text="A", list="inbox")
    _add(tmp_store, text="B", list="work")
    assert cmd_ls(Namespace(store_path=tmp_store, list=None, all=False)) == 0
    assert cmd_ls(Namespace(store_path=tmp_store, list="work", all=False)) == 0
    assert cmd_ls(Namespace(store_path=tmp_store, list=None, all=True)) == 0


def test_lists_runs(tmp_store):
    _add(tmp_store, list="work")
    assert cmd_lists(Namespace(store_path=tmp_store)) == 0


def test_today_runs(tmp_store):
    _add(tmp_store, text="Due", due=date.today().isoformat())
    assert cmd_today(Namespace(store_path=tmp_store)) == 0


def test_edit_updates_fields(tmp_store):
    _add(tmp_store, text="Old")
    args = Namespace(store_path=tmp_store, id=1, name="New", type=None,
                     due=None, list=None, desc=None)
    assert cmd_edit(args) == 0
    assert storage.load(tmp_store)["items"][0]["name"] == "New"


def test_edit_unknown_id_errors(tmp_store):
    args = Namespace(store_path=tmp_store, id=99, name="x", type=None,
                     due=None, list=None, desc=None)
    assert cmd_edit(args) == 1


def test_done_marks_done(tmp_store):
    _add(tmp_store)
    assert cmd_done(Namespace(store_path=tmp_store, id=1)) == 0
    assert storage.load(tmp_store)["items"][0]["done"] is True


def test_done_unknown_id_errors(tmp_store):
    assert cmd_done(Namespace(store_path=tmp_store, id=99)) == 1


def test_rm_deletes(tmp_store):
    _add(tmp_store)
    assert cmd_rm(Namespace(store_path=tmp_store, id=1)) == 0
    assert storage.load(tmp_store)["items"] == []


def test_rm_unknown_id_errors(tmp_store):
    assert cmd_rm(Namespace(store_path=tmp_store, id=99)) == 1
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_commands.py -v`
Expected: FAIL (command modules not found).

- [ ] **Step 3: Implement the command modules**

`src/todotoday/commands/add.py`:

```python
from rich.console import Console

from todotoday import render, storage
from todotoday.dates import parse_due

_console = Console()


def cmd_add(args) -> int:
    due = None
    if args.due is not None:
        try:
            due = parse_due(args.due)
        except ValueError as exc:
            _console.print(f"[red]{exc}[/red]")
            return 1
    store = storage.load(args.store_path)
    item = storage.add_item(store, name=args.text, list=args.list,
                            type=args.type, due=due, desc=args.desc)
    storage.save(args.store_path, store)
    _console.print(f"Added [bold]#{item['id']}[/bold] to [bold]{item['list']}[/bold].")
    items = [i for i in store["items"] if i["list"] == item["list"]]
    render.render_items(items, title=item["list"])
    return 0
```

`src/todotoday/commands/ls.py`:

```python
from todotoday import render, storage


def cmd_ls(args) -> int:
    store = storage.load(args.store_path)
    if args.all:
        names = sorted({i["list"] for i in store["items"]})
        if not names:
            render.render_items([], title="all")
            return 0
        for name in names:
            items = [i for i in store["items"] if i["list"] == name]
            render.render_items(items, title=name)
        return 0
    name = args.list or "inbox"
    items = [i for i in store["items"] if i["list"] == name]
    render.render_items(items, title=name)
    return 0
```

`src/todotoday/commands/lists.py`:

```python
from rich.console import Console
from rich.table import Table

from todotoday import storage

_console = Console()


def cmd_lists(args) -> int:
    store = storage.load(args.store_path)
    names = sorted({i["list"] for i in store["items"]})
    if not names:
        _console.print("No lists yet. Add an item with 'todotoday add'.")
        return 0
    table = Table(title="Lists", title_justify="left", header_style="bold")
    table.add_column("List")
    table.add_column("Open", justify="right")
    for name in names:
        open_count = sum(
            1 for i in store["items"] if i["list"] == name and not i["done"]
        )
        table.add_row(name, str(open_count))
    _console.print(table)
    return 0
```

`src/todotoday/commands/today.py`:

```python
from datetime import date

from todotoday import render, storage


def cmd_today(args) -> int:
    today = date.today().isoformat()
    store = storage.load(args.store_path)
    due = [
        i for i in store["items"]
        if not i["done"] and i["due"] is not None and i["due"] <= today
    ]
    due.sort(key=lambda i: (i["due"], i["list"]))
    render.render_today(due, today=today)
    return 0
```

`src/todotoday/commands/edit.py`:

```python
from rich.console import Console

from todotoday import render, storage
from todotoday.dates import parse_due

_console = Console()


def cmd_edit(args) -> int:
    store = storage.load(args.store_path)
    if storage.find_item(store, args.id) is None:
        _console.print(f"[red]No item with id {args.id}.[/red]")
        return 1
    fields = {}
    if args.name is not None:
        fields["name"] = args.name
    if args.type is not None:
        fields["type"] = args.type
    if args.list is not None:
        fields["list"] = args.list
    if args.desc is not None:
        fields["desc"] = args.desc
    if args.due is not None:
        try:
            fields["due"] = parse_due(args.due)
        except ValueError as exc:
            _console.print(f"[red]{exc}[/red]")
            return 1
    item = storage.update_item(store, args.id, **fields)
    storage.save(args.store_path, store)
    items = [i for i in store["items"] if i["list"] == item["list"]]
    render.render_items(items, title=item["list"])
    return 0
```

`src/todotoday/commands/done.py`:

```python
from rich.console import Console

from todotoday import storage

_console = Console()


def cmd_done(args) -> int:
    store = storage.load(args.store_path)
    item = storage.update_item(store, args.id, done=True)
    if item is None:
        _console.print(f"[red]No item with id {args.id}.[/red]")
        return 1
    storage.save(args.store_path, store)
    _console.print(f"Marked [bold]#{item['id']}[/bold] done.")
    return 0
```

`src/todotoday/commands/rm.py`:

```python
from rich.console import Console

from todotoday import storage

_console = Console()


def cmd_rm(args) -> int:
    store = storage.load(args.store_path)
    if not storage.delete_item(store, args.id):
        _console.print(f"[red]No item with id {args.id}.[/red]")
        return 1
    storage.save(args.store_path, store)
    _console.print(f"Removed [bold]#{args.id}[/bold].")
    return 0
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_commands.py -v`
Expected: PASS (12 tests).

- [ ] **Step 5: Commit**

```bash
git add src/todotoday/commands tests/test_commands.py
git commit -m "feat: command functions for add/ls/lists/today/edit/done/rm"
```

---

### Task 6: Argument parsing and CLI entry point

Wire the subcommands, inject `store_path`, and dispatch. End-to-end verification via the installed `todotoday` script.

**Files:**
- Rewrite: `src/todotoday/args.py`, `src/todotoday/cli.py`
- Test: `tests/test_cli.py`

**Interfaces:**
- Consumes: all `cmd_*` functions (Task 5), `storage.default_store_path` (Task 2).
- Produces:
  - `build_parser() -> argparse.ArgumentParser` — every subparser sets `func` to its `cmd_*` and every parsed namespace ends up with `store_path` set (default `storage.default_store_path()`).
  - `main(argv: list[str] | None = None) -> int` — parse, call `args.func(args)`, return its exit code.

- [ ] **Step 1: Write failing tests**

`tests/test_cli.py`:

```python
from todotoday import storage
from todotoday.cli import main


def test_add_then_ls_via_main(tmp_store, capsys):
    rc = main(["--store", str(tmp_store), "add", "Email Sam", "--list", "work"])
    assert rc == 0
    store = storage.load(tmp_store)
    assert store["items"][0]["name"] == "Email Sam"
    out = capsys.readouterr().out
    assert "work" in out


def test_done_via_main(tmp_store):
    main(["--store", str(tmp_store), "add", "A"])
    rc = main(["--store", str(tmp_store), "done", "1"])
    assert rc == 0
    assert storage.load(tmp_store)["items"][0]["done"] is True


def test_unknown_id_returns_1(tmp_store):
    assert main(["--store", str(tmp_store), "rm", "42"]) == 1


def test_no_command_errors():
    # argparse exits with code 2 when a required subcommand is missing
    import pytest
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_cli.py -v`
Expected: FAIL (`main` does not accept argv / no `--store`).

- [ ] **Step 3: Rewrite `args.py`**

```python
import argparse

from todotoday import storage
from todotoday.commands.add import cmd_add
from todotoday.commands.ls import cmd_ls
from todotoday.commands.lists import cmd_lists
from todotoday.commands.today import cmd_today
from todotoday.commands.edit import cmd_edit
from todotoday.commands.done import cmd_done
from todotoday.commands.rm import cmd_rm


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="todotoday", description="A simple, readable to-do manager."
    )
    parser.add_argument(
        "--store", dest="store_path", type=str, default=None,
        help="Path to the JSON store (defaults to XDG data dir).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new item")
    p_add.add_argument("text", help="What the item is")
    p_add.add_argument("--list", default="inbox", help="List name (default: inbox)")
    p_add.add_argument("--type", default="task", help="task, event, or note")
    p_add.add_argument("--due", default=None, help="e.g. today, friday, 2026-12-25")
    p_add.add_argument("--desc", default="", help="Longer description")
    p_add.set_defaults(func=cmd_add)

    p_ls = sub.add_parser("ls", help="Show a list")
    p_ls.add_argument("--list", default=None, help="List name (default: inbox)")
    p_ls.add_argument("--all", action="store_true", help="Show every list")
    p_ls.set_defaults(func=cmd_ls)

    p_lists = sub.add_parser("lists", help="Show all list names and counts")
    p_lists.set_defaults(func=cmd_lists)

    p_today = sub.add_parser("today", help="Show items due today or overdue")
    p_today.set_defaults(func=cmd_today)

    p_edit = sub.add_parser("edit", help="Edit an item")
    p_edit.add_argument("id", type=int)
    p_edit.add_argument("--name", default=None)
    p_edit.add_argument("--type", default=None)
    p_edit.add_argument("--due", default=None)
    p_edit.add_argument("--list", default=None)
    p_edit.add_argument("--desc", default=None)
    p_edit.set_defaults(func=cmd_edit)

    p_done = sub.add_parser("done", help="Mark an item done")
    p_done.add_argument("id", type=int)
    p_done.set_defaults(func=cmd_done)

    p_rm = sub.add_parser("rm", help="Delete an item")
    p_rm.add_argument("id", type=int)
    p_rm.set_defaults(func=cmd_rm)

    return parser
```

- [ ] **Step 4: Rewrite `cli.py`**

```python
import sys
from pathlib import Path

from todotoday import storage
from todotoday.args import build_parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.store_path = (
        Path(args.store_path) if args.store_path else storage.default_store_path()
    )
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest tests/test_cli.py -v`
Expected: PASS (4 tests).

- [ ] **Step 6: Run the full suite and a real end-to-end smoke**

Run:
```bash
pytest -q
TODO=$(mktemp -d)/todo.json
todotoday --store "$TODO" add "Email Sam" --list work --type task --due friday
todotoday --store "$TODO" add "Buy milk" --list groceries --type note
todotoday --store "$TODO" lists
todotoday --store "$TODO" today
todotoday --store "$TODO" done 1
todotoday --store "$TODO" ls --all
todotoday --store "$TODO" rm 2
```
Expected: all tests pass; each command prints readable output with no traceback.

- [ ] **Step 7: Commit**

```bash
git add src/todotoday/args.py src/todotoday/cli.py tests/test_cli.py
git commit -m "feat: argparse wiring and CLI entry point"
```

---

### Task 7: README update

Document the commands so the tool is usable without reading code.

**Files:**
- Modify: `README.md`

**Interfaces:**
- Consumes: the final command surface (Task 6).
- Produces: user-facing docs. No tests.

- [ ] **Step 1: Rewrite `README.md`**

```markdown
# ToDoToday

A simple, readable command-line to-do manager. Organize items into named
lists, tag them by type, give them due dates, and see what's due today.

Built in Python following the Zen of Python — *"Simple is better than complex."*

## Install

```bash
pip install -e .
```

## Usage

```bash
todotoday add "Email Sam" --list work --type task --due friday
todotoday ls                 # show the inbox list
todotoday ls --list work     # show a specific list
todotoday ls --all           # show every list
todotoday lists              # list names with open counts
todotoday today              # everything due today or overdue
todotoday edit 1 --due monday --desc "re: Q3"
todotoday done 1             # mark done (kept, struck-through)
todotoday rm 1               # delete permanently
```

- **Lists** are created on the fly — just `add --list <name>`. Default is `inbox`.
- **Types**: `task` (cyan), `event` (magenta), `note` (dim). Any string works.
- **Due dates** accept `today`, `tomorrow`, weekday names, and ISO dates.

## Data

Items are stored as human-readable JSON at
`~/.local/share/todotoday/todo.json` (override with `--store <path>`).
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: document commands in README"
```

---

## Self-Review Notes

- **Spec coverage:** storage (Task 2), dates (Task 3), rendering + colors + empty states (Task 4), all seven commands incl. `today` cross-list view (Task 5), CLI wiring + defaults (Task 6), cleanup/deps (Task 1), docs (Task 7). Every spec section maps to a task.
- **Type consistency:** item dict shape and `cmd_*(args) -> int` signatures are identical across Tasks 2/5/6; `parse_due` signature matches between Tasks 3 and 5; `render_items`/`render_today` signatures match between Tasks 4 and 5.
- **Placeholders:** none — every code and test step contains full content.
- **Note on `--store`:** added as a global flag (not in the spec's command list) purely to make Tasks 5–6 testable against temp stores; it defaults to the spec's store path, so default behavior is unchanged.
