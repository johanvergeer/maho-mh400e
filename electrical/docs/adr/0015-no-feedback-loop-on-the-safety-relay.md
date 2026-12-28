---
status: accepted
date: 2026-12-28
---

# Bridge the feedback loop of the safety relay

The feedback loop `Y1`/`Y2` of the safety relay gets a wire bridge. The STO reports of the drives and
the VFD do not go through it, as sheet 22 draws, but to LinuxCNC over EtherCAT. Sources are in
[the finding](../findings/safety-relay-feedback-loop.md).

## Why

- PL d does not need it, for the drives nor for the VFD.
- The VFD has no contact for it, so the spindle would stay outside the loop.
- The drives and the VFD notice a lost channel themselves, and then need a power cycle.
- The EDM output of a drive is a transistor. The relay data sheet does not show whether that works on
  `Y1`/`Y2`.

## Considered options

- **A loop through the three servo drives:** works without software, also after a power cycle. But it
  leaves out the spindle, and it is not proven that the parts fit together.
- **A contact of brake relay `=F1+L1-K2` in the loop:** the relay then refuses a reset when `-K2` is
  welded, also without LinuxCNC. It takes an extra contact block. Without it, danger takes two faults:
  a welded relay and a check that LinuxCNC skips. STO then still removes the torque.

## Conditions

- After an emergency stop and after switching on, LinuxCNC checks that each drive reports `AL500` and
  the VFD `STO`. It waits until STO has been on for more than 1 second in all of them, also in the
  vertical axis with its delay. Otherwise it switches no drive on, and names the drive and the
  channel. It also refuses when the emergency stop was too short to check.
- LinuxCNC checks before each start of the spindle that `-K2` is off
  ([ADR-0013](0013-spindle-brake-closes-at-once.md)).
- These checks are extra. The emergency stop does not depend on them.
- **The bridge goes away when the safety relay gets a contact extension, or switches a contactor that
  a safety function needs.** Their normally closed contacts then go in the loop. This matters for the
  choice in [#21](https://github.com/johanvergeer/maho-mh400e/issues/21).

## Accepted risk

When LinuxCNC skips the check, the machine can be used with one stuck channel after a power cycle. The
other channel still stops it.

Tests: T33 and T108 to T110 in [`commissioning.md`](../../commissioning.md).
