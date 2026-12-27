---
status: needs review
date: 2025-12-22
formerly: MDR-S2
---

# Stop with STO in an emergency

An emergency stop runs through two hardwired channels and a safety relay to the STO inputs of all
servo drives. It does not depend on software, and no software may inhibit, delay or override it.
Recovery takes a deliberate action by the operator.

STO acts at once, except on the vertical axis (Z). The horizontal axes may coast: at their low speed
that is a few centimetres by estimate, and the motor no longer pushes. The dynamic brake of the
drive is switched on because it costs nothing, but nothing depends on it
([finding](../findings/stopping-the-axes.md)). This replaces the earlier requirement that the axes
brake actively, as the original did.

What an emergency stop switches off, and how a reset works, is in [`hazards.md`](../../hazards.md). The
required level is PL d ([ADR-0010](0010-safety-functions-at-pl-d.md)).

The motor stops the vertical axis before STO removes its torque, with a fixed delay in the safety
relay: [ADR-0011](0011-controlled-stop-for-the-vertical-axis.md).

In a normal stop the VFD slows the spindle down and the brake only holds it
([ADR-0009](0009-spindle-with-vfd.md)). MDR-S2 said that engaging at high speed can damage the brake.
That is wrong: it may stop the spindle from full speed ([finding](../findings/spindle-motor.md)).

## Needs review

- **Spindle brake:** find out in the original schematic whether a timer was used, and how to connect
  the brake now that there is a VFD: [#2](https://github.com/johanvergeer/maho-mh400e/issues/2).
- MDR-S2 reasoned that STO allows a controlled deceleration, and that this is enough to stop the
  spindle. That is wrong: STO removes the torque at once, so an axis or spindle coasts. A controlled
  stop before the torque is removed is SS1.
- SS1 was rejected for the horizontal axes: the motor keeps its torque for at least 0.2 s, the
  shortest delay of the safety relay (`db_en_psr_24dc_esd_5x1_1x2_300_102104_en_06.pdf`, PDF 5),
  also when someone is trapped or the drive is faulty.
- MDR-S2 called the result fully safety-compliant. No source supports that yet.
