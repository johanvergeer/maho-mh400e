---
status: accepted with risk
date: 2026-12-26
---

# Fit the guard switches in a later phase

The original machine had a switch on the spindle cap, added later because of occupational safety
rules ([finding](../findings/original-functions.md)). The new machine starts without switches on the
spindle cap and the other guards. The maintainer wants a working machine first, knows that it does
not meet the occupational safety rules until then, and accepts that risk.

**The risk:** nothing prevents the spindle or an axis from moving while a guard is open, also after
a program error or with a bystander present.

## Until the switches are fitted

- Guards stay closed while cutting.
- With a guard open: only setting up, at low speed, hands away from moving parts, and nobody else at
  the machine.
- Hands near the spindle only with the emergency stop pressed.
- The emergency stop and STO work from the first power-up. This decision does not postpone them.
- **Private use only: no paid work on the machine.** That starts after the guards and their switches
  are fitted, and the owner has completed the CE assessment. The law allows this order for private
  use from 20 January 2027, so the machine is not used for work before that date
  ([finding](../findings/legal-requirements.md)).

## Consequences

- The design follows Annex III of Regulation (EU) 2023/1230 now, and the technical file grows with
  it. Otherwise paid work or a sale could need a new design later.
- The safety circuit gets terminals for the guard switches now, closed by labelled jumpers (C20 in
  [`changes.md`](../../changes.md)).
- The guard switches need a setting mode, because an edge finder turns while the operator stands at
  the open guard. A key switch selects it. It allows jogging only, at low axis and spindle speed,
  and no program.
- For the CE assessment, spindle and axes may then move only while the operator holds a control
  ([finding](../findings/legal-requirements.md)). An enabling switch does that. It is wired to STO:
  letting go or squeezing it fully stops everything.
- STO cannot limit a speed, and the manuals of the drives and the VFD describe no safely limited speed.
  LinuxCNC limits the speed, for private use only. **The risk:** after a software fault the machine
  moves too fast until the operator lets go. The maintainer accepts that.
- Keep room for a safety relay that watches the speed, with its sensors. Whether paid work needs it
  is decided in the CE assessment.
