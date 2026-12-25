# schematic-review

Keeps the review comments in a numbered copy of the schematic PDF, for the
[review of the electrical design](https://github.com/johanvergeer/maho-mh400e/issues/9).

`reviews.schematic` in [`data/index.toml`](../../data/index.toml) names the original, its hash and
the folder with the copies. The app names each copy after the export, such as
`2025-12-29_1526_review-01.pdf`. The highest number counts, and no copy is ever overwritten.

## A round

1. Read the replies: `uv run schematic-review read data/index.toml`. A comment marked `NOTE` was
   placed by the maintainer. `Only in` means an answer in an older copy, which the next copy would
   miss: copy it into a reply. `Status:` is a status that the maintainer set in Acrobat.
2. Make the next copy: `uv run schematic-review next data/index.toml changes.toml`. Use `-` instead
   of a file name to read the changes from stdin.
3. Put the questions under "Antwoord nodig" in the chat too. The maintainer answers there or in
   Acrobat, and never has to search the PDF for changes.

`next` refuses while a program such as Acrobat has any copy open, because answers that are not saved
yet would be lost. `read` warns about it.

The app starts from the latest copy, so replies stay. It checks that the sheets still look like the
original.

The last page, "Wat is er nieuw", lists every comment that the maintainer has not answered yet, open
questions first. Two columns mark what is new or changed since the previous copy. An answered or
green comment appears once more when it changed, and then leaves the list. A reply from Claude puts
it back. A status in Acrobat counts as an answer: `Accepted` or `Completed` means agreed, `Rejected`
or `Cancelled` means that Claude has to look again. Each line links to its sheet, and the first
bookmark leads back to the page. The page comes last so that page number and sheet number stay
equal.

## Changes

```toml
[[comment]]                # new, or an existing id to change its text or color
id = "C1"                  # number of the change or issue
color = "orange"           # red = wrong, orange = to be worked out, green = checked and right
text = "Uitleg. Vraag: klopt dit?"  # what follows "Vraag:" is listed as an open question
places = [                 # only for a new comment; the first place carries the text
  { sheet = 7, find = "-K3" },             # text that occurs once on the sheet
  { sheet = 7, rect = [518, 258, 552, 292] },  # or left, top, right, bottom in points
]

[[reply]]                  # below an existing comment
id = "C1"
text = "Ja, klopt"
author = "Johan (chat)"    # leave out for Claude
color = "green"            # optional
```

- The app puts the number in front of the text. Rectangles of one comment on the same sheet form a
  group, which Acrobat shows as one comment. On another sheet the text is repeated.
- Change the comment itself for a small correction. Use a reply when the idea behind it changes.
- When a question is answered, take it out of the text, so that it leaves the list.
- Copy an answer from the chat into a reply.
- Write comments in Dutch and keep them short. The details stay in `electrical/changes.md`.
