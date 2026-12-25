"""The `schematic-review` command."""

import tomllib
from pathlib import Path
from typing import Annotated

import pymupdf
import typer

from schematic_review.comments import maintainer_texts, read_comments
from schematic_review.copy import make_next
from schematic_review.versions import load_review

app = typer.Typer(no_args_is_help=True)

Index = Annotated[Path, typer.Argument(exists=True, dir_okay=False, help="The data index, `data/index.toml`.")]


@app.callback()
def main() -> None:
    """Keeps the review comments in a numbered copy of the schematic PDF."""


@app.command("next")
def next_version(
    index: Index,
    changes: Annotated[typer.FileText, typer.Argument(help="TOML with the changes, or `-` for stdin.")],
) -> None:
    """Make the next review copy from the latest one."""
    try:
        typer.echo(make_next(load_review(index), tomllib.loads(changes.read())))
    except (ValueError, KeyError) as error:
        typer.echo(f"No version made: {error}", err=True)
        raise typer.Exit(1) from error


@app.command()
def read(index: Index) -> None:
    """Show the comments and replies in the latest review copy."""
    review = load_review(index)
    latest = review.latest()
    if latest is None:
        typer.echo("There is no review copy yet.", err=True)
        raise typer.Exit(1)
    typer.echo(latest.name)
    for name in review.opened():
        typer.echo(f"Still open, unsaved answers are not shown: {name}")
    with pymupdf.open(latest) as doc:
        comments = read_comments(doc)
    for comment in comments:
        if "/" in comment.key and not comment.replies:
            continue
        name = comment.key or "NOTE"
        typer.echo(f"\n{name}, sheet {comment.sheet}, {comment.color or 'no color'}, {comment.author}:")
        typer.echo(f"  {comment.text}")
        for reply in comment.replies:
            typer.echo(f"  > {reply.author}: {reply.text}")
    for path in sorted(set(review.versions().values()) - {latest}):
        with pymupdf.open(path) as doc:
            missed = maintainer_texts(read_comments(doc)) - maintainer_texts(comments)
        for key, text in sorted(missed):
            typer.echo(f"\nOnly in {path.name}: {key}: {text}")
