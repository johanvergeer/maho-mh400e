---
status: needs review
date: 2026-12-28
---

# Block the tool clamp by time, and the spindle by STO

The hydraulic pump releases the tool, so pump and spindle block each other in hardware.

- **Pump only when the spindle stands still:** a time relay starts counting when brake relay
  `=F1+L1-K2` drops out. After the set time its contact closes in the wire to the coil of the pump
  contactor. LinuxCNC is the second check: it asks for the pump only when the spindle has stopped.
- **Spindle only when the pump is off:** two normally closed contacts of the pump contactor, one
  in each STO wire of the VFD. While the pump runs, the spindle motor has no torque, whatever
  LinuxCNC asks.

Sources are in [the finding](../findings/spindle-brake-control.md).

## Why

- The time is longer than the spindle coasts **without** its brake, so a worn brake does not matter.
- The relay counts from the brake relay, not from a speed report of the VFD, which can say zero
  while the spindle coasts.
- A broken wire or a lost supply keeps the pump off. After a power failure the time starts again.
- The original also used time, but skipped it after an emergency stop. This one does not.
- Preventing an unexpected start is a normal use of STO, not only the emergency stop.

## Considered options

- **Standstill relay,** which measures at the motor: a real measurement, but more expensive, and
  it has to work with a VFD. This is the alternative when the waiting time turns out too long.
- **Pulse sensor on the motor:** optional in this design, so the interlock may not need it.
- **"Zero speed" of the VFD:** follows its output, not the spindle.

## Conditions

- The time is set after measuring how long the spindle coasts without its brake (T103), with a
  margin.
- The normally closed contacts of the pump contactor follow its main contacts, also when one is
  welded: [#25](https://github.com/johanvergeer/maho-mh400e/issues/25).
- LinuxCNC checks at each tool change that the VFD reports `STO`, which shows a stuck contact.
  Clearing that report never starts the spindle.
- No wire fault may put 24 V on the STO wires behind these contacts.

## Needs review

It becomes `accepted` when these are settled in
[#21](https://github.com/johanvergeer/maho-mh400e/issues/21):

- One fault does not release the tool, but LinuxCNC does not simply count as a channel for PL d
  ([ADR-0010](0010-safety-functions-at-pl-d.md)). A second time relay may be needed.
- Whether the contacts go straight into the STO wires, or through a safety module.

Tests: T53, T54, T71 and T103 to T105 in [`commissioning.md`](../../commissioning.md).
