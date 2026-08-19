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
