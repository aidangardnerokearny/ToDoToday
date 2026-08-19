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
