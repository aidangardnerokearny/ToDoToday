def main() -> int:
    """Placeholder entry point; wired up in a later task."""
    from todotoday.args import build_parser

    build_parser().parse_args()
    return 0
