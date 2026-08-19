import argparse
from todotoday.commands.add import cmd_add
from todotoday.commands.done import cmd_done


def build_parser():
    parser = argparse.ArgumentParser(prog="todotoday")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a new item")
    add_parser.add_argument("text")
    add_parser.set_defaults(func=cmd_add)

    done_parser = subparsers.add_parser("done", help="Mark item done")
    done_parser.add_argument("id", type=int)
    done_parser.set_defaults(func=cmd_done)

    return parser


