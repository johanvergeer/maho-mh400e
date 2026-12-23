# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the
codebase.

## Before exploring, read these

- **`GLOSSARY-MAP.md`** at the root: it points at the `GLOSSARY.md` of each domain. Read the ones
  relevant to the topic.
- **`docs/adr/`** for decisions that cross domains, and **`<domain>/docs/adr/`** for the others.
- **`<domain>/docs/findings/`**: answers that were already worked out, with their source.
- **`electrical/changes.md`** for anything that uses the schematic or its bill of materials.

The domains are `electrical`, `mechanical`, `calculations` and `manuals`.

If any of these files don't exist, **proceed silently**. Don't flag their absence; don't suggest
creating them upfront. The `/domain-modeling` skill (reached via `/grill-with-docs` and
`/improve-codebase-architecture`) creates them lazily when terms or decisions actually get resolved.

## File structure

```text
/
├── GLOSSARY-MAP.md
├── docs/adr/                  ← decisions that cross domains
└── <domain>/
    ├── GLOSSARY.md
    └── docs/
        ├── adr/               ← decisions of this domain
        └── findings/
```

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a
test name), use the term as defined in `GLOSSARY.md`. Don't drift to synonyms the glossary
explicitly avoids.

If the concept you need isn't in the glossary yet, that's a signal: either you're inventing language
the project doesn't use (reconsider) or there's a real gap (note it for `/domain-modeling`).

## Flag ADR conflicts

If your output contradicts an existing ADR, surface it explicitly rather than silently overriding:

> _Contradicts ADR-0007 (event-sourced orders), but worth reopening because…_
