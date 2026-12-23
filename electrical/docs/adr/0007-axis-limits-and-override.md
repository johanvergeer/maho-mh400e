---
status: needs review
date: 2025-12-22
formerly: MDR-S3
---

# Axis limit switches are a last resort, with a manual override

The limit switches are hardwired and only protect the machine against overtravel. They are not used
for homing or normal motion. When one trips, the axis stops at once and the machine goes into a fault
state, without automatic recovery. The operator uses an override switch to move away from the limit,
restricted in distance and direction, so that recovery is always deliberate.

This is machine protection, not personal safety. It is separate from the emergency stop, and must
never inhibit or replace it.

## Considered options

- **Use the feedback circuit Y1/Y2 of the safety relay:** rejected in MDR-S3, because it would add
  wiring and complexity without meaningful safety, and could create false assumptions about the
  state.

## Consequences

- Recovery is slower than an automatic one, and operators must know the procedure.
- The software gets more complex, the hardware stays simple.

## Needs review

The schematic does use Y1/Y2. In the wire list of export `2025-12-29_1526`, the loop from
`=F36+L1-S1:Y1` to `:Y2` runs through the STO connectors of the three servo drives and the VFD, with
signal name `SAFETY_FEEDBACK`. Which of the two has to
change is open: [#6](https://github.com/johanvergeer/maho-mh400e/issues/6).
