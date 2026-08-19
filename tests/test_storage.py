from todotoday import storage


def test_load_missing_returns_empty(tmp_store):
    store = storage.load(tmp_store)
    assert store == {"next_id": 1, "items": []}


def test_add_item_assigns_incrementing_ids():
    store = {"next_id": 1, "items": []}
    a = storage.add_item(store, name="a", list="inbox", type="task", due=None, desc="")
    b = storage.add_item(store, name="b", list="inbox", type="task", due=None, desc="")
    assert a["id"] == 1 and b["id"] == 2
    assert store["next_id"] == 3
    assert a["done"] is False


def test_next_id_survives_deletion():
    store = {"next_id": 1, "items": []}
    storage.add_item(store, name="a", list="inbox", type="task", due=None, desc="")
    assert storage.delete_item(store, 1) is True
    c = storage.add_item(store, name="c", list="inbox", type="task", due=None, desc="")
    assert c["id"] == 2  # id 1 not reused


def test_find_and_update_and_delete():
    store = {"next_id": 1, "items": []}
    storage.add_item(store, name="a", list="inbox", type="task", due=None, desc="")
    assert storage.find_item(store, 1)["name"] == "a"
    assert storage.find_item(store, 99) is None
    updated = storage.update_item(store, 1, name="renamed", done=True)
    assert updated["name"] == "renamed" and updated["done"] is True
    assert storage.update_item(store, 99, name="x") is None
    assert storage.delete_item(store, 1) is True
    assert storage.delete_item(store, 1) is False


def test_save_then_load_roundtrips(tmp_store):
    store = {"next_id": 1, "items": []}
    storage.add_item(store, name="a", list="work", type="event", due="2026-08-19", desc="d")
    storage.save(tmp_store, store)
    assert tmp_store.exists()
    assert storage.load(tmp_store) == store


def test_default_store_path_honors_xdg(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    p = storage.default_store_path()
    assert p == tmp_path / "todotoday" / "todo.json"


def test_load_invalid_json_raises_storeerror(tmp_store):
    tmp_store.write_text("{ this is not valid json", encoding="utf-8")
    import pytest

    with pytest.raises(storage.StoreError):
        storage.load(tmp_store)
