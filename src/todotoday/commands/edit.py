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
