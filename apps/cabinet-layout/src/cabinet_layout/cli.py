"""The `cabinet-layout` command."""

from pathlib import Path
from typing import Annotated

import typer

from cabinet_layout.layout import back_wall, side_wall
from cabinet_layout.model import find_problems
from cabinet_layout.sizes import load_sizes
from cabinet_layout.svg import render

app = typer.Typer(no_args_is_help=True)


@app.callback()
def main() -> None:
    """Draws the layout of the control cabinet."""
    # Without a callback, Typer drops the subcommand name while there is only one command.


@app.command()
def draw(
    dimensions: Annotated[Path, typer.Argument(exists=True, dir_okay=False, help="TOML list of part sizes.")],
    output: Annotated[Path, typer.Argument(dir_okay=False, help="SVG file to write.")],
) -> None:
    """Draw the walls, and report parts that overlap, do not fit or lack clearance."""
    sizes = load_sizes(dimensions)
    back, side = back_wall(sizes), side_wall(sizes)
    output.write_text(render(back, side), encoding="utf-8")
    problems = find_problems(back) + find_problems(side)
    for problem in problems:
        typer.echo(problem, err=True)
    if problems:
        raise typer.Exit(1)
