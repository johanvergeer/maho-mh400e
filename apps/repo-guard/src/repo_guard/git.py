"""Questions to git about the current repository."""

import subprocess


def own_email() -> str | None:
    """Return the address that git uses for commits here."""
    result = subprocess.run(["git", "config", "user.email"], capture_output=True, text=True, check=False)
    return result.stdout.strip() or None
