from todotoday.cli import main


def test_corrupt_store_prints_friendly_message(tmp_store, capsys):
    tmp_store.write_text("{ not json", encoding="utf-8")
    rc = main(["--store", str(tmp_store), "lists"])
    assert rc == 1
    out = capsys.readouterr().out
    assert "not valid JSON" in out
