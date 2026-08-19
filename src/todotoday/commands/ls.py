from todotoday import render, storage


def cmd_ls(args) -> int:
    store = storage.load(args.store_path)
    if args.all:
        names = sorted({i["list"] for i in store["items"]})
        if not names:
            render.render_items([], title="all")
            return 0
        for name in names:
            items = [i for i in store["items"] if i["list"] == name]
            render.render_items(items, title=name)
        return 0
    name = args.list or "inbox"
    items = [i for i in store["items"] if i["list"] == name]
    render.render_items(items, title=name)
    return 0
