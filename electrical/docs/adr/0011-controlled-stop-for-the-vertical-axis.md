---
status: needs review
date: 2026-12-27
---

# Stop the vertical axis under power before STO

In an emergency stop the motor of the vertical axis first brakes the axis itself. The mechanical
brake then closes, and only then does the safety relay remove the torque with STO. This is a
controlled stop, SS1. The spindle and the horizontal axes keep STO at once
([ADR-0006](0006-emergency-stop-with-sto.md)).

1. LinuxCNC reads the emergency stop and commands a quick stop. The motor stops the axis and holds
   it.
2. The drive closes the brake, in at most 110 ms.
3. After a fixed time, about 0.4 s to start with, the safety relay removes the torque through both
   STO channels. At the same moment it cuts the supply of the brake.

Step 3 does not depend on step 1 and 2. Numbers and sources are in
[the finding](../findings/stopping-the-axes.md#the-vertical-axis).

## Why

- The brake in the motor is for holding, and stopping a moving axis with it may damage it. Delta has
  no spare part for it, so a worn brake means a new motor.
- A worn brake gives no warning: the table can fall while the operator trusts the brake.
- Someone who is trapped gains little from STO at once, because the brake then holds the table in
  the same place.
- The German accident insurers prefer this stop too, if the risk assessment permits it.

## Considered options

- **STO and brake at once:** simpler, no software, no extra contacts, and the torque is gone at once
  when a drive or LinuxCNC gives wrong commands. But every emergency stop during movement wears the
  brake. This is the fallback when the safety relay becomes too expensive
  ([#21](https://github.com/johanvergeer/maho-mh400e/issues/21)).
- **Brake later than STO:** the table is then loose for a moment. Rejected.

## Conditions

- The safety relay removes the torque after the fixed time, whatever LinuxCNC or the drive does.
  Software cannot make that time longer.
- The time is as short as the measurements allow (T75).
- The safety relay can apply the brake by itself (C25).
- The drive keeps its alarm for missing EtherCAT data: never switch `P3.022` off or make it slower.
- The emergency stop is also tested while LinuxCNC does not react (T76).

## Accepted risks

- When LinuxCNC or the drive gives wrong commands, the motor can push on until the time has passed:
  by estimate 2 cm at 2.5 m/min.
- The brake sits before the toothed belt. When the belt breaks, nothing holds the table
  ([hazard H9](../../hazards.md)).

## Needs review

It becomes `accepted` when the safety relay is chosen, with three delayed contacts at PL d, and its
cost is known: [#21](https://github.com/johanvergeer/maho-mh400e/issues/21).
