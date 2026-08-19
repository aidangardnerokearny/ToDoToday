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
