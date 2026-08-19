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
