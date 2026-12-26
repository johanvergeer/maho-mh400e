---
status: needs review
date: 2025-12-22
formerly: MDR-S2
---

# Stop with STO in an emergency

An emergency stop runs through two hardwired channels and a safety relay to the STO inputs of all
servo drives. It does not depend on software, and no software may inhibit, delay or override it.
Recovery takes a deliberate action by the operator.

Only the vertical axis (Z) has a brake. How it engages in an emergency stop is not decided yet. It has
to meet two requirements at once: the table must not drop, and the servo motor must not be damaged.

In a normal stop the VFD slows the spindle down and the brake only holds it
([ADR-0009](0009-spindle-with-vfd.md)). MDR-S2 said that engaging at high speed can damage the brake.
That is wrong: it may stop the spindle from full speed ([finding](../findings/spindle-motor.md)).

## Needs review

- **Brake of the vertical axis:** how to meet both requirements is open: [#4](https://github.com/johanvergeer/maho-mh400e/issues/4). MDR-S2 delayed
  the brake with a timer, but then the table can drop as soon as the motor loses its torque.
- **Spindle brake:** find out in the original schematic whether a timer was used, and how to connect
  the brake now that there is a VFD: [#2](https://github.com/johanvergeer/maho-mh400e/issues/2).
- **Braking of the axes:** the original short-circuited the axis motors, which braked them
  ([finding](../findings/original-functions.md)). The axes must brake actively again, at a cost that
  fits a hobby machine. How is open: [#20](https://github.com/johanvergeer/maho-mh400e/issues/20).
- MDR-S2 reasoned that STO allows a controlled deceleration, and that this is enough to stop the
  spindle. That is wrong: STO removes the torque at once, so an axis or spindle coasts. A controlled
  stop before the torque is removed is SS1.
- MDR-S2 called the result fully safety-compliant. No source supports that yet.
