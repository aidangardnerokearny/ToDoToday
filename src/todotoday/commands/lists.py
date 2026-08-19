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
