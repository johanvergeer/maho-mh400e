---
status: accepted
date: 2026-12-28
---

# Close the spindle brake at once in an emergency stop

In an emergency stop the spindle brake closes at the same moment as STO removes the torque. In a
normal stop the VFD slows the spindle down first. Relay `=F1+L1-K2` releases the brake, and
its coil gets 24 V through two contacts in series:

1. the contact of the safety relay that opens in an emergency stop;
2. relay output `RY1` of the VFD, with function "RUN".

Either one closes the brake. Sources are in [the finding](../findings/spindle-brake-control.md).

## Why

- A coasting spindle stays dangerous for longer. The brake may stop it from full speed, and the
  original did so at every stop.
- What `RY1` does during STO is likely, but not in the manual. The safety relay makes that
  irrelevant for the emergency stop, for one wire and no extra part.
- `RY1` also closes the brake after a fault of the VFD, without LinuxCNC. The contact of the safety
  relay does not open then.

## Considered options

- **Coasting in an emergency stop, and braking afterwards:** less wear, but more time in which
  someone can get hurt.
- **LinuxCNC controls the brake,** as drawn: a software fault then brakes or releases it at any
  speed.
- **Only `RY1`:** one ordinary relay then decides whether the spindle brakes in an emergency stop.

## Conditions

- `-K2` also switches the DC side of the brake. Otherwise it closes about 0.5 s later. The original
  switched only the AC side, but the manufacturer does not allow that for emergency braking.
- `-K2` is a `CAD32BL`: it is rated for that DC, and its contacts are mechanically linked.
- LinuxCNC starts the spindle in steps: check that `-K2` reports that it is off, enable the VFD at
  speed 0, wait until `-K2` reports that it is on, wait 0.2 s, and only then give a speed. When `-K2`
  is on too early, it refuses to start: the relay may be welded. Without the second report within
  0.5 s, or when it goes away while turning, it stops the spindle with a fault.
- LinuxCNC takes the VFD out of RUN when the spindle stands still, because the brake is open until
  then.
- LinuxCNC checks at each start that `Pr.02-13` is 1. The factory setting would release the brake
  when the VFD has a fault.
- `RY1` is measured on the bench before the brake is connected (T99). If it does not do what is
  expected, this decision is looked at again.

## Accepted risk

When a contact of `-K2` welds, the spindle can coast in an emergency stop. STO still removes the
torque, and LinuxCNC refuses the next start.

Tests: T47, T48, T99 to T102 and T110 in [`commissioning.md`](../../commissioning.md).
