"""The `repo-guard` command."""

from pathlib import Path
from typing import Annotated

import typer

from repo_guard.git import own_email
from repo_guard.publishable import find_problems

app = typer.Typer(no_args_is_help=True)


@app.callback()
def main() -> None:
    """Checks that keep a repository fit to publish."""
    # Without a callback, Typer drops the subcommand name while there is only one command.


def _report(messages: list[str]) -> None:
    for message in messages:
        typer.echo(message, err=True)
    if messages:
        raise typer.Exit(1)


@app.command()
def publishable(files: Annotated[list[Path], typer.Argument(exists=True, dir_okay=False)]) -> None:
    """Refuse e-mail addresses, phone numbers, prices and home folder paths."""
    own = own_email()
    _report(
        [
            f"{file}:{number}: {kind}"
            for file in files
            for number, kind in find_problems(file.read_text(encoding="utf-8", errors="replace"), [own] if own else [])
        ]
    )
