"""Rules for content that must not end up in a public repository."""

import re
from collections.abc import Collection

# Addresses of services, not of people.
SERVICE_EMAILS = frozenset({"noreply@anthropic.com", "git@github.com"})
EXAMPLE_DOMAINS = ("@example.com", "@example.org")

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}")
PATTERNS = {
    "phone number": re.compile(r"(?<![\w.+-])(?:\+31|0031)[ -]?(?:\(0\))?(?:[ -]?\d){9}(?!\d)"),
    "mobile number": re.compile(r"(?<![\w.+-])06[ -]?(?:\d[ -]?){7}\d(?![\w-])"),
    "price": re.compile(r"(?:€|\bEUR)\s?\d|\d\s?(?:€|EUR\b)"),
    "home folder path": re.compile(r"/(?:Users|home)/[\w.-]+|[A-Za-z]:\\Users\\[\w.-]+"),
}


def find_problems(text: str, own_emails: Collection[str] = ()) -> list[tuple[int, str]]:
    """Return the line number and kind of each problem, without repeating the content."""
    allowed = SERVICE_EMAILS | {email.lower() for email in own_emails}
    problems = []
    for number, line in enumerate(text.splitlines(), start=1):
        emails = [email.lower() for email in EMAIL.findall(line)]
        if any(email not in allowed and not email.endswith(EXAMPLE_DOMAINS) for email in emails):
            problems.append((number, "e-mail address"))
        problems += [(number, kind) for kind, pattern in PATTERNS.items() if pattern.search(line)]
    return problems
