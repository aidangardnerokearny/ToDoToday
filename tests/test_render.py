from todotoday import render


def _item(**over):
    base = {"id": 1, "name": "a", "list": "inbox", "type": "task",
            "due": None, "desc": "", "done": False}
    base.update(over)
    return base


def test_type_style_known_types():
    assert render.type_style("task") == "cyan"
    assert render.type_style("event") == "magenta"
    assert render.type_style("note") == "dim"


def test_type_style_unknown_type_defaults():
    assert render.type_style("whatever") == "white"


def test_render_items_empty_does_not_raise(capsys):
    render.render_items([], title="inbox")
    out = capsys.readouterr().out
    assert "Nothing here." in out


def test_render_items_with_rows_shows_name(capsys):
    render.render_items([_item(name="Email Sam")], title="inbox")
    out = capsys.readouterr().out
    assert "Email Sam" in out


def test_render_today_empty(capsys):
    render.render_today([], today="2026-08-19")
    out = capsys.readouterr().out
    assert "Nothing due today" in out


def test_render_today_with_rows(capsys):
    render.render_today([_item(name="Overdue", due="2026-08-01")],
                        today="2026-08-19")
    out = capsys.readouterr().out
    assert "Overdue" in out
