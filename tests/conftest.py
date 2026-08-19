from pathlib import Path

import pytest


@pytest.fixture
def tmp_store(tmp_path) -> Path:
    """Path to a not-yet-created store file inside a temp dir."""
    return tmp_path / "todo.json"
