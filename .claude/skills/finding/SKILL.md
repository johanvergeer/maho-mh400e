---
name: finding
description: Write, correct or extend a finding in docs/findings/. Use when a question has been worked out from a source, when an issue gets its answer, or when a finding turns out wrong or incomplete.
---

# Findings

A finding is the worked-out answer to one question, traceable to its source. It lives in
`docs/findings/` of its domain, in a file named after its subject: `original-spindle-brake.md`.

1. **Search** the findings of all domains for the subject. When one exists, change that file: each
   subject has one finding.

2. **Read the source yourself**: open the page or sheet. Notes, forum posts and AI-written text only
   tell you where to look. Done when every fact you will write has a source with page or sheet.

3. **Try to refute the answer.** Look for a page, a second contact or a later revision that
   contradicts it. Done when you have followed every reference on the pages you cite. For a safety
   subject, also list the ways it can fail.

4. **Write** it in this order:
   - the source as an ID from `data/index.toml`, with pages or sheets, and a link to the issue;
   - the answer, in bold, in one or two sentences;
   - the details, each with its page or sheet;
   - what is still unknown, and whether it can still be found out.

   Mark a conclusion as one: "The schematic does not say this; it follows from ...". Name
   contradicting sources side by side.

5. **Connect** it. Add a missing source to `data/index.toml`. When you corrected a finding, check
   everything that links to it (`git grep <file name>`). A choice that follows from it goes in an ADR,
   and a deviation from the schematic in `electrical/changes.md`; both link to the finding.

6. **Show** the text to the user, with the proposed issue comment. Commit after approval, then place
   the comment with a link. Propose closing the issue only when all its questions are answered.
