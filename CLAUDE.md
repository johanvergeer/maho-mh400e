# Maho MH400E retrofit

The hub for the retrofit. It replaces scattered copies, so every fact has **one owner** here:
link to the owner instead of repeating it.

## Language

Write everything in this repo in English, including commits and issues. The user chats in Dutch,
English or a mix. Quote a Dutch or German term from a manual or nameplate as it is, and add the
English term.

## Asking first

- Show new or changed content and get approval before you commit it.
- Ask for every deletion separately, naming what goes. Approval for a list of moves does not
  cover deletions.

## Git

- Use Conventional Commits, with the domain as scope where it fits:
  `docs(electrical): add wire color ADR`.
- Commit directly to `main`. Create a branch only when the user calls the work an experiment.
- Stage new files before you run `prek`: it skips untracked files.

## Fit to publish

The repo is public, history included. Prices, contacts, quotes and
personal data belong in `private/` in the data folder, which has its own `index.toml`. Before each
commit, read the staged diff for them: `repo-guard publishable` only catches patterns.

## Domains

`electrical` (with the control cabinet and safety), `mechanical`, `calculations` and `manuals`.
Each keeps its own `GLOSSARY.md`, `docs/adr/` and `docs/findings/`, created when there is something
to put in them. Decisions that cross domains go in the root `docs/adr/`.

Before researching a question or opening a PDF, search `docs/findings/`. Write or correct a finding
with the `finding` skill.

For facts about a part, check the manufacturer's documents in `suppliers.documents` in the data folder
before you search the internet. `electrical/parts/manufacturer_part_references.yaml` lists the file
and useful pages per part. Search online only for what is missing there, and say what was missing.

Suppliers take documents offline. Before you rely on one found online, save it unchanged in the
folder of its manufacturer in `suppliers.documents`, and add it to
`manufacturer_part_references.yaml`. Cite the saved file, not the link.

The same goes for laws, official guides and standards: save them unchanged in `legal.documents`, with
the date or edition in the name. Save a standard there only when its licence allows a copy, and never
put its text in this repo.

## Where a point goes

What we know about it decides the place, without exceptions:

| What we know                            | Place                         |
|-----------------------------------------|-------------------------------|
| Not known yet, or still to be done      | GitHub issue                  |
| Worked out, with source and page number | `docs/findings/`              |
| Chosen, and why                         | ADR in `docs/adr/`            |
| The schematic must differ               | `electrical/changes.md`       |
| Has to be tested on the machine         | `electrical/commissioning.md` |
| Can injure someone                      | `electrical/hazards.md`       |
| What a term means                       | `GLOSSARY.md`                 |

Correct a finding in place when it is wrong. Replace an ADR with a new one when the choice changes.

A point moves down the table as it gets clearer, and skips the rows it does not need. Link to the
issue instead of repeating its questions. Close an issue with a link to where the answer is.

Issues: propose title and gist, and create one only after the user's approval. Give each one a
domain label and `question` or `task`. Add `safety` or `at-machine` where it applies.

### Hazards

`electrical/hazards.md` lists every hazard the electrical design controls, and what an emergency stop
switches off. Neither list is ever complete. When something new comes up, also in a conversation or
in another subject, add it in the same change and tell the user.

### Tests on the machine

`electrical/commissioning.md` lists every test for connecting and starting the machine. Keep it up to
date without being asked:

- When anything comes up that has to be tested or measured on the machine, add it in the same change,
  also when it comes up in a conversation or belongs to another subject.
- Every entry in `electrical/changes.md` needs a test there, or a reason why not.
- A ticket is done only when its tests are in the list. When a decision changes, update its tests.
- Give each test an expected result and a source, and link to it from elsewhere instead of repeating
  it.

## Code

- Code lives in `apps/` and `libs/`; domain folders hold data and docs.
- Set third-party versions in the root `pyproject.toml` (`constraint-dependencies`). Members list
  the bare package name.
- Kotlin code is built by Gradle from the root. Set its versions in `gradle/libs.versions.toml`, and
  list each Kotlin member in `settings.gradle.kts` and in `workspace.exclude` of the root
  `pyproject.toml`.
- Build command line tools with Typer. Give each purpose its own app, named after what it does.

## Data folder

`data/index.toml` lists every file and folder there that this repo refers to. When you add a
reference, add its entry in the same commit, and refer to it by its ID, such as `manuals.scans`.
Before each commit, check the staged diff for references without an entry.

Files there are originals: leave them unedited, and give a new version a new name. Many are
online-only in Dropbox, so reading or hashing one downloads it. Do that per file, not for a tree.

## Related repos

`repos.toml` lists them. Each sits in the parent folder of the main checkout, also when you work in
a git worktree. When you need one that is missing, report it with its `git clone` command.

## Electrical schematic

The SolidWorks Electrical export of 2025-12-29 is leading and frozen, because there is no licence
at the moment. Record every deviation in `electrical/changes.md`.

## Axis names

**Z is the vertical axis** in this project. The original Maho documentation calls that axis Y, and
so may any older source. Establish which naming a source uses before you rely on a bare Y or Z, and
write "vertical axis" or "cross axis" where it could be misread.

## Safety

A safety decision becomes `accepted` with all three:

1. a source with page number: a standard or the manufacturer's manual;
2. the user's approval, after you actively searched for ways it can fail;
3. a described test on the machine, in `electrical/commissioning.md`.

The user may overrule this. Push back when that cuts a corner, then record the reason and use the
status `accepted with risk`.

## Agent skills

### Issue tracker

GitHub Issues, through `gh`. Get approval before creating one. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default roles, next to our own labels. See `docs/agents/triage-labels.md`.

### Domain docs

Multi-context: one context per domain. See `docs/agents/domain.md`.
