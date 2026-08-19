import argparse

from todotoday import storage
from todotoday.commands.add import cmd_add
from todotoday.commands.ls import cmd_ls
from todotoday.commands.lists import cmd_lists
from todotoday.commands.today import cmd_today
from todotoday.commands.edit import cmd_edit
from todotoday.commands.done import cmd_done
from todotoday.commands.rm import cmd_rm


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="todotoday", description="A simple, readable to-do manager."
    )
    parser.add_argument(
        "--store", dest="store_path", type=str, default=None,
        help="Path to the JSON store (defaults to XDG data dir).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new item")
    p_add.add_argument("text", help="What the item is")
    p_add.add_argument("--list", default="inbox", help="List name (default: inbox)")
    p_add.add_argument("--type", default="task", help="task, event, or note")
    p_add.add_argument("--due", default=None, help="e.g. today, friday, 2026-12-25")
    p_add.add_argument("--desc", default="", help="Longer description")
    p_add.set_defaults(func=cmd_add)

    p_ls = sub.add_parser("ls", help="Show a list")
    p_ls.add_argument("--list", default=None, help="List name (default: inbox)")
    p_ls.add_argument("--all", action="store_true", help="Show every list")
    p_ls.set_defaults(func=cmd_ls)

    p_lists = sub.add_parser("lists", help="Show all list names and counts")
    p_lists.set_defaults(func=cmd_lists)

    p_today = sub.add_parser("today", help="Show items due today or overdue")
    p_today.set_defaults(func=cmd_today)

    p_edit = sub.add_parser("edit", help="Edit an item")
    p_edit.add_argument("id", type=int)
    p_edit.add_argument("--name", default=None)
    p_edit.add_argument("--type", default=None)
    p_edit.add_argument("--due", default=None)
    p_edit.add_argument("--list", default=None)
    p_edit.add_argument("--desc", default=None)
    p_edit.set_defaults(func=cmd_edit)

    p_done = sub.add_parser("done", help="Mark an item done")
    p_done.add_argument("id", type=int)
    p_done.set_defaults(func=cmd_done)

    p_rm = sub.add_parser("rm", help="Delete an item")
    p_rm.add_argument("id", type=int)
    p_rm.set_defaults(func=cmd_rm)

    return parser
