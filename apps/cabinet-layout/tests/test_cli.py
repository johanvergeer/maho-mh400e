from pathlib import Path

from typer.testing import CliRunner

from cabinet_layout.cli import app

DIMENSIONS = Path(__file__).parents[3] / "electrical/cabinet/dimensions.toml"


def test_the_layout_fits_with_the_current_sizes(tmp_path: Path) -> None:
    output = tmp_path / "layout.svg"

    result = CliRunner().invoke(app, ["draw", str(DIMENSIONS), str(output)])

    assert result.output == ""
    assert result.exit_code == 0
    assert "=F1-J1" in output.read_text(encoding="utf-8")


def test_a_part_that_became_too_high_is_reported(tmp_path: Path) -> None:
    sizes = tmp_path / "dimensions.toml"
    text = DIMENSIONS.read_text(encoding="utf-8")
    sizes.write_text(text.replace("height = 164", "height = 230"), encoding="utf-8")

    result = CliRunner().invoke(app, ["draw", str(sizes), str(tmp_path / "layout.svg")])

    assert result.exit_code == 1
    assert "=F1-K1* is too close to wiring duct" in result.output
