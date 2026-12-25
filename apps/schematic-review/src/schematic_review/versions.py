"""Where the original and the numbered review copies are."""

import hashlib
import re
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Review:
    """The original schematic and the folder with its review copies."""

    original: Path
    folder: Path

    @property
    def export(self) -> str:
        """Name of the export folder that holds the original."""
        return self.original.parent.name

    def versions(self) -> dict[int, Path]:
        """Return the existing review copies of this export by number."""
        pattern = re.compile(rf"{re.escape(self.export)}_review-(\d+)\.pdf")
        found = {}
        if self.folder.is_dir():
            for path in self.folder.iterdir():
                if match := pattern.fullmatch(path.name):
                    found[int(match[1])] = path
        return found

    def latest(self) -> Path | None:
        """Return the review copy with the highest number."""
        versions = self.versions()
        return versions[max(versions)] if versions else None

    def next_path(self) -> Path:
        """Return where the next review copy goes."""
        number = max(self.versions(), default=0) + 1
        return self.folder / f"{self.export}_review-{number:02}.pdf"

    def opened(self) -> list[str]:
        """Return the review copies that a program has open, where unsaved answers may be waiting."""
        paths = [str(path) for _, path in sorted(self.versions().items())]
        if not paths:
            return []
        command = ["lsof", "-w", "-F", "cn", "--", *paths]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.stderr:  # the exit code is also 1 when a file is not open
            raise ValueError(f"cannot check for open review copies: {result.stderr.strip()}")
        found, program = set(), ""
        for line in result.stdout.splitlines():
            if line.startswith("c"):
                program = line[1:]
            elif line.startswith("n"):
                found.add(f"{Path(line[1:]).name} in {program}")
        return sorted(found)


def load_review(index: Path) -> Review:
    """Read `reviews.schematic` from the data index, and check that the original is unchanged."""
    data = tomllib.loads(index.read_text(encoding="utf-8"))
    root = Path(data["root"]).expanduser()
    entry = data["reviews"]["schematic"]
    original = root / entry["original"]
    if hashlib.sha256(original.read_bytes()).hexdigest() != entry["original_sha256"]:
        raise ValueError(f"{original.name} differs from its sha256 in {index}")
    return Review(original, root / entry["path"])
