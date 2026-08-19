from todotoday import storage
from todotoday.cli import main


def test_add_then_ls_via_main(tmp_store, capsys):
    rc = main(["--store", str(tmp_store), "add", "Email Sam", "--list", "work"])
    assert rc == 0
    store = storage.load(tmp_store)
    assert store["items"][0]["name"] == "Email Sam"
    out = capsys.readouterr().out
    assert "work" in out


def test_done_via_main(tmp_store):
    main(["--store", str(tmp_store), "add", "A"])
    rc = main(["--store", str(tmp_store), "done", "1"])
    assert rc == 0
    assert storage.load(tmp_store)["items"][0]["done"] is True


def test_unknown_id_returns_1(tmp_store):
    assert main(["--store", str(tmp_store), "rm", "42"]) == 1


def test_no_command_errors():
    # argparse exits with code 2 when a required subcommand is missing
    import pytest
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2
