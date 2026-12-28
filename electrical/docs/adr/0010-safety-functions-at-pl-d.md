---
status: accepted
date: 2026-12-27
---

# Build the safety functions for PL d

A performance level (PL) says how unlikely it is that a safety function fails when it is needed, from
`a` (low) to `e` (high). We design for **PL d**: stopping the spindle and axes, preventing an
unexpected start, and keeping the tool clamped while the spindle turns. One fault may not disable such
a function.

The risk graph asks for PL e when an injury is serious, exposure is frequent and avoiding it is hardly
possible. The level may be one lower when the event itself is unlikely
(`ifa-report-2-2017e-functional-safety-2019.pdf` in `legal.documents`, PDF 32 to 34). How often hands
are near the spindle depends on the project, so we do not rely on "seldom". We lower it because:

- hands go near the spindle only with the emergency stop pressed
  ([ADR-0008](0008-guard-switches-later.md));
- for unexpected start, category 3 with PL d applies in most cases
  (`dguv-fbhm-005-gravity-loaded-axes-2021-08-17.pdf` in `legal.documents`, PDF 8).

## Considered options

- **PL c:** the minimum for an emergency stop, according to
  [IDEC on ISO 13850](https://www.idec.com/en-eu/solutions/safety/law/iso-iec/iso13850) (read on
  2026-12-27; the standard itself was not read). One channel can be enough, so one fault can disable
  the stop.
- **PL e:** the control must then monitor the EDM signal of every drive (`Manual_ASDA-B3.pdf`, PDF
  161), and the VFD itself does not get beyond PL d (`Manual_MS300.pdf`, PDF 783). The cost does not
  fit a hobby machine.

## Consequences

- PL d is the goal, not yet the result. The calculation follows once the parts are chosen in
  [#21](https://github.com/johanvergeer/maho-mh400e/issues/21).
- Each STO channel is tested on its own every 3 months, because an emergency stop opens both at
  once and does not prove that each one works alone. Two test buttons make that possible without
  touching the wiring (C26).
- The brake of the vertical axis has no calculated level. An automatic brake test takes its place
  ([finding](../findings/stopping-the-axes.md)).
- Before paid work, the level is assessed again.
- Tests: T24 to T32, T68 to T74 and T75 to T78 in [`commissioning.md`](../../commissioning.md).
