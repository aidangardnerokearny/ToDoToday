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
