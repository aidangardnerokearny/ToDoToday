from datetime import date

from todotoday import render, storage


def cmd_today(args) -> int:
    today = date.today().isoformat()
    store = storage.load(args.store_path)
    due = [
        i for i in store["items"]
        if not i["done"] and i["due"] is not None and i["due"] <= today
    ]
    due.sort(key=lambda i: (i["due"], i["list"]))
    render.render_today(due, today=today)
    return 0
