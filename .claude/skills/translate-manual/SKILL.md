---
name: translate-manual
description: Translate scanned pages of an original machine manual to English LaTeX under manuals/. Use when translating new pages, continuing or correcting a translation, or starting a new manual.
---

# Translate a manual

1. **Find the scan** in `<folder>/` under `manuals.scans` (see `data/index.toml`), with the same
   folder name as in this repo. Turn the pages you need into images, outside the repo:
   `pdftoppm -jpeg -r 300 -f <first> -l <last> <scan>.pdf <temporary folder>/page`.
2. **Read the rules for this manual** in `<folder>.md` next to this file, if it exists. They win
   over the rules below. For a new manual, agree on its rules with the user and record them there.
3. **Translate** page by page. A page is done when every heading, paragraph, table row, figure and
   note of the scan is in the LaTeX. Mark what you cannot read with `% TODO: unreadable` and report
   it.
4. **Build** with `latexmk -pdf main.tex`. Done when it builds without errors and without new
   undefined references.
5. **Compare** the built pages with the scan. Check every number, unit, part number and sign: a wrong
   value in a manual can damage the machine.

## Rules for all manuals

- Translate only what is there: add no text or explanation.
- Use the terms an American machinist or electrician would use, and use them consistently.
- Keep the order and structure of the original.
- Turn underlined text, except headers, into `\textbf{}`.
- Turn a page that holds only a table into a `tabularx` table.
- Leave out handwritten notes, unless they hold relevant data.
- Keep the preamble in `main.tex` as it is, and write only the content.
- Give an image a name that says what it shows, such as `program_list.jpg`, and reuse it when the same
  image returns. Store it in `images/` and leave that folder out of the path.
