# ToDoToday — CLI To-Do Manager Design

**Date:** 2026-08-19
**Status:** Approved

## Purpose

A simple, minimal command-line to-do manager. Users add, edit, and delete
items from the terminal, organize them into arbitrary named lists, tag each
item with a type, and see everything due today across all lists. Usability
and readability of output are first-class goals.

Guiding principle (from the README): *"Simple is better than complex."*

## Scope

In scope:
- Add / edit / delete (`rm`) items.
- Mark items done (kept as a struck-through record, not removed).
- Arbitrary named lists (implicit — just a string on each item).
- Item types (`task`, `event`, `note`) with color coding.
- Optional due dates with friendly parsing.
- A cross-list `today` view (due today or overdue).
- Readable `rich`-rendered tables.

Out of scope (YAGNI):
- Separate persisted list objects, recurring items, reminders/notifications,
  priorities, subtasks, sync, config files, multi-user.

## Data Model

A single human-readable JSON store at:

```
~/.local/share/todotoday/todo.json
```

Shape:

```json
{
  "next_id": 4,
  "items": [
    {
      "id": 1,
      "name": "Email Sam",
      "list": "work",
      "type": "task",
      "due": "2026-08-19",
      "desc": "re: Q3",
      "done": false
    }
  ]
}
```

Field notes:
- `id` — global monotonically increasing integer. Items are referenced by
  `id` for `edit` / `done` / `rm` regardless of which list they belong to.
  `next_id` is stored so ids are never reused even after deletion.
- `name` — required, the item text.
- `list` — the named list this item belongs to. Lists are implicit: a list
  "exists" iff at least one item references it. Default `inbox`.
- `type` — one of `task`, `event`, `note` (free-form allowed, but only these
  three get dedicated colors). Default `task`.
- `due` — ISO date string (`YYYY-MM-DD`) or `null`/absent when unset.
- `desc` — longer free-text description, default empty string.
- `done` — boolean, default `false`.

## Module Structure

```
src/todotoday/
  cli.py            # main(): build parser, parse args, dispatch to args.func
  args.py           # argparse setup for all subcommands
  storage.py        # pure-ish functions over the JSON store
  render.py         # rich rendering: tables, today view, color per type
  dates.py          # parse friendly due-date input -> ISO date string
  commands/
    add.py          # cmd_add
    ls.py           # cmd_ls
    lists.py        # cmd_lists
    today.py        # cmd_today
    edit.py         # cmd_edit
    done.py         # cmd_done
    rm.py           # cmd_rm
```

Files removed from the current scaffold (replaced by the JSON model):
`create.py`, top-level `done.py`, `utils.py`, and `objects/` (`lists.py`,
`items.py`). The stray `__init_.py` (typo) is fixed to `__init__.py`.

### Responsibilities

- **storage.py** — the only module that touches the filesystem. Functions:
  - `load(path) -> dict` — read store, returning a fresh empty store if the
    file does not exist.
  - `save(path, store)` — write store (pretty-printed JSON), creating parent
    dirs as needed.
  - `add_item(store, **fields) -> item` — assign next id, append.
  - `find_item(store, id) -> item | None`.
  - `update_item(store, id, **fields) -> item | None`.
  - `delete_item(store, id) -> bool`.
  - `default_store_path() -> Path` — resolves `~/.local/share/todotoday/todo.json`
    (honors `$XDG_DATA_HOME` if set).
  These are pure functions over an in-memory `store` dict (except `load`/`save`
  and `default_store_path`), so they unit-test without the CLI.

- **render.py** — turns items into readable `rich` output. Columns:
  `ID, Name, Type, Due, List, Desc`. Type drives row/text color
  (task=cyan, event=magenta, note=dim). Done items render dim + struck-through.
  Overdue due dates render red in the `today` view. Empty lists render a
  clear "Nothing here" message rather than an empty table.

- **dates.py** — `parse_due(text) -> str` accepting `today`, `tomorrow`,
  weekday names (next occurrence), and anything `python-dateutil` can parse
  (e.g. ISO dates). Returns an ISO `YYYY-MM-DD` string. Raises a
  `ValueError` with a friendly message on unparseable input.

- **commands/** — one thin function per subcommand. Each receives the parsed
  `args`, loads the store, mutates via `storage`, saves, and renders via
  `render`. No business logic beyond wiring.

- **args.py / cli.py** — argparse subcommand wiring; `cli.main()` builds the
  parser, parses, and calls `args.func(args)`.

## Commands

```
todotoday add "Email Sam" [--list work] [--type task] [--due friday] [--desc "..."]
todotoday ls [--list work] [--all]
todotoday lists
todotoday today
todotoday edit <id> [--name ...] [--type ...] [--due ...] [--list ...] [--desc ...]
todotoday done <id>
todotoday rm <id>
```

Behavior:
- `add` — defaults: `--list inbox`, `--type task`, no due, empty desc. Prints
  the created item's id and renders the affected list.
- `ls` — no args shows the `inbox` list; `--list NAME` shows that list;
  `--all` shows every list, grouped by list name. Done items included but
  visually de-emphasized.
- `lists` — shows each list name with its count of open (not-done) items.
- `today` — items whose `due` is today or earlier (overdue) and not done,
  across all lists, sorted by due date then list. Overdue in red.
- `edit <id>` — updates only the flags provided; unspecified fields unchanged.
  `--due` re-parsed via `dates.parse_due`.
- `done <id>` — sets `done = true` (kept as a struck-through record).
- `rm <id>` — deletes the item permanently.

## Error Handling

- Unknown `id` (`edit`/`done`/`rm`): friendly message
  `No item with id <n>.`, non-zero exit.
- Unparseable `--due`: friendly message naming the accepted formats.
- Empty list / no items due today: a clear "Nothing here" / "Nothing due
  today " message instead of an empty table.
- Missing store file on read: treated as an empty store (no error).

## Dependencies

- `rich` — table rendering (already used in the scaffold).
- `python-dateutil` — flexible date parsing (already imported in the scaffold).

Both declared in `pyproject.toml` `[project].dependencies`.

## Testing

- **storage.py** — unit tests against a temp file path: add assigns
  incrementing ids, `next_id` survives deletion, find/update/delete behave,
  `load` of a missing file yields an empty store, `save`+`load` round-trips.
- **dates.py** — `parse_due` for `today`, `tomorrow`, a weekday, an ISO date,
  and an invalid string (raises `ValueError`).
- **commands** — call each `cmd_*` with a lightweight fake `args`
  (`argparse.Namespace`) pointed at a temp store, asserting the store's state
  after the call (item created / updated / marked done / removed). Rendering
  is smoke-tested (does not raise), not asserted character-by-character.

## Success Criteria

- `pip install -e .` then `todotoday add "..."`, `ls`, `lists`, `today`,
  `edit`, `done`, `rm` all work end-to-end against the real store.
- Output is readable at a glance: aligned columns, color-coded types, clear
  empty states.
- Data persists across invocations in the JSON store.
