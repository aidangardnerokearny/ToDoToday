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
    try:
        return args.func(args)
    except storage.StoreError as exc:
        from rich.console import Console

        Console().print(f"[red]{exc}[/red]")
        return 1


if __name__ == "__main__":
    sys.exit(main())
