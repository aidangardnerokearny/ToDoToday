from argparse import Namespace
from datetime import date

from todotoday import storage
from todotoday.commands.add import cmd_add
from todotoday.commands.ls import cmd_ls
from todotoday.commands.lists import cmd_lists
from todotoday.commands.today import cmd_today
from todotoday.commands.edit import cmd_edit
from todotoday.commands.done import cmd_done
from todotoday.commands.rm import cmd_rm


def _add(store_path, text="Task A", list="inbox", type="task", due=None, desc=""):
    args = Namespace(store_path=store_path, text=text, list=list,
                     type=type, due=due, desc=desc)
    return cmd_add(args)


def test_add_creates_item(tmp_store):
    assert _add(tmp_store, text="Email Sam", list="work") == 0
    store = storage.load(tmp_store)
    assert len(store["items"]) == 1
    assert store["items"][0]["name"] == "Email Sam"
    assert store["items"][0]["list"] == "work"


def test_add_parses_due(tmp_store):
    args = Namespace(store_path=tmp_store, text="x", list="inbox",
                     type="event", due="2026-12-25", desc="")
    assert cmd_add(args) == 0
    assert storage.load(tmp_store)["items"][0]["due"] == "2026-12-25"


def test_add_bad_due_returns_error(tmp_store):
    args = Namespace(store_path=tmp_store, text="x", list="inbox",
                     type="task", due="nonsense", desc="")
    assert cmd_add(args) == 1
    assert storage.load(tmp_store)["items"] == []


def test_ls_default_and_specific(tmp_store):
    _add(tmp_store, text="A", list="inbox")
    _add(tmp_store, text="B", list="work")
    assert cmd_ls(Namespace(store_path=tmp_store, list=None, all=False)) == 0
    assert cmd_ls(Namespace(store_path=tmp_store, list="work", all=False)) == 0
    assert cmd_ls(Namespace(store_path=tmp_store, list=None, all=True)) == 0


def test_lists_runs(tmp_store):
    _add(tmp_store, list="work")
    assert cmd_lists(Namespace(store_path=tmp_store)) == 0


def test_today_runs(tmp_store):
    _add(tmp_store, text="Due", due=date.today().isoformat())
    assert cmd_today(Namespace(store_path=tmp_store)) == 0


def test_edit_updates_fields(tmp_store):
    _add(tmp_store, text="Old")
    args = Namespace(store_path=tmp_store, id=1, name="New", type=None,
                     due=None, list=None, desc=None)
    assert cmd_edit(args) == 0
    assert storage.load(tmp_store)["items"][0]["name"] == "New"


def test_edit_unknown_id_errors(tmp_store):
    args = Namespace(store_path=tmp_store, id=99, name="x", type=None,
                     due=None, list=None, desc=None)
    assert cmd_edit(args) == 1


def test_done_marks_done(tmp_store):
    _add(tmp_store)
    assert cmd_done(Namespace(store_path=tmp_store, id=1)) == 0
    assert storage.load(tmp_store)["items"][0]["done"] is True


def test_done_unknown_id_errors(tmp_store):
    assert cmd_done(Namespace(store_path=tmp_store, id=99)) == 1


def test_rm_deletes(tmp_store):
    _add(tmp_store)
    assert cmd_rm(Namespace(store_path=tmp_store, id=1)) == 0
    assert storage.load(tmp_store)["items"] == []


def test_rm_unknown_id_errors(tmp_store):
    assert cmd_rm(Namespace(store_path=tmp_store, id=99)) == 1


def test_today_filters_and_sorts(tmp_store, monkeypatch):
    from datetime import date, timedelta

    from todotoday import storage
    from todotoday.commands import today as today_mod

    today = date.today()
    yesterday = (today - timedelta(days=1)).isoformat()
    todate = today.isoformat()
    tomorrow = (today + timedelta(days=1)).isoformat()

    store = {"next_id": 1, "items": []}
    storage.add_item(store, name="overdue-b", list="bwork", type="task", due=yesterday, desc="")  # id 1
    storage.add_item(store, name="overdue-a", list="awork", type="task", due=yesterday, desc="")  # id 2
    storage.add_item(store, name="due-today", list="zwork", type="task", due=todate, desc="")      # id 3
    storage.add_item(store, name="future", list="inbox", type="task", due=tomorrow, desc="")        # id 4 (excluded)
    storage.add_item(store, name="no-due", list="inbox", type="task", due=None, desc="")            # id 5 (excluded)
    done = storage.add_item(store, name="done-overdue", list="inbox", type="task", due=yesterday, desc="")  # id 6
    done["done"] = True  # excluded
    storage.save(tmp_store, store)

    captured = {}

    def fake_render_today(items, *, today):
        captured["items"] = items
        captured["today"] = today

    monkeypatch.setattr(today_mod.render, "render_today", fake_render_today)

    rc = cmd_today(Namespace(store_path=tmp_store))
    assert rc == 0
    # future (4), no-due (5), and done (6) excluded; overdue+today kept,
    # sorted by (due, list): awork(2) before bwork(1) on same due, then due-today(3)
    assert [i["id"] for i in captured["items"]] == [2, 1, 3]
    assert captured["today"] == todate
