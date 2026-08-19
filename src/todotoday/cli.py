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
