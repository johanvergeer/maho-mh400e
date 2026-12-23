import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from repo_guard.cli import app


def test_publishable_names_the_line_but_not_the_content(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)
    subprocess.run(["git", "init", "-q"], check=True)
    subprocess.run(["git", "config", "user.email", "me@home.nl"], check=True)
    Path("note.md").write_text("me@home.nl\nyou@home.nl\n", encoding="utf-8")

    result = CliRunner().invoke(app, ["publishable", "note.md"])

    assert result.exit_code == 1
    assert result.output == "note.md:2: e-mail address\n"
